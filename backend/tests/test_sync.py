"""Tests de POST /api/traces/sync avec le faux client Strava.

Il faut Postgres et Redis (docker compose up -d).
"""

from datetime import datetime, timedelta, timezone

import pytest

from app.extensions import db, redis, strava
from app.models import Athlete, Trace
from app.strava import sync
from app.strava.errors import StravaError, StravaRateLimited, StravaUnauthorized
from app.strava.fake import ACTIVITIES, FAKE_ATHLETE_ID

SYNC = "/api/traces/sync"
LOGIN = "/api/auth/strava/login"
LOCK = f"sync:lock:{FAKE_ATHLETE_ID}"


@pytest.fixture
def logged_in(client, database):
    redis.client.delete(LOCK)
    client.get(LOGIN)
    yield client
    redis.client.delete(LOCK)


def count_traces(app):
    with app.app_context():
        return db.session.query(Trace).count()


def get_trace(app, activity_id):
    with app.app_context():
        return db.session.get(Trace, activity_id)


def spy_on_list_activities(monkeypatch):
    """Enregistre les appels au faux client, sans changer ses réponses."""
    calls = []
    real = strava.client.list_activities

    def spy(access_token, page, per_page, after=None):
        calls.append({"access_token": access_token, "page": page, "after": after})
        return real(access_token, page=page, per_page=per_page, after=after)

    monkeypatch.setattr(strava.client, "list_activities", spy)
    return calls


def test_returns_401_without_session(client):
    assert client.post(SYNC).status_code == 401


class TestImport:
    def test_imports_every_activity(self, app, logged_in):
        response = logged_in.post(SYNC)

        assert response.status_code == 200
        assert response.get_json() == {"imported": len(ACTIVITIES)}
        assert count_traces(app) == len(ACTIVITIES)

    def test_maps_strava_fields_to_columns(self, app, logged_in):
        activity = next(a for a in ACTIVITIES if a["map"]["summary_polyline"])

        logged_in.post(SYNC)

        trace = get_trace(app, activity["id"])
        assert trace.athlete_id == FAKE_ATHLETE_ID
        assert trace.name == activity["name"]
        assert trace.sport_type == activity["sport_type"]
        assert trace.distance_m == activity["distance"]
        assert trace.elevation_gain_m == activity["total_elevation_gain"]
        assert trace.moving_time_s == activity["moving_time"]
        assert trace.start_date == datetime.fromisoformat(activity["start_date"])
        assert trace.polyline == activity["map"]["summary_polyline"]

    def test_stores_null_when_there_is_no_polyline(self, app, logged_in):
        activity = next(a for a in ACTIVITIES if not a["map"]["summary_polyline"])

        logged_in.post(SYNC)

        assert get_trace(app, activity["id"]).polyline is None

    def test_reads_every_page_until_an_empty_one(self, app, logged_in, monkeypatch):
        monkeypatch.setattr(sync, "PER_PAGE", 25)
        calls = spy_on_list_activities(monkeypatch)

        logged_in.post(SYNC)

        assert [c["page"] for c in calls] == [1, 2, 3, 4]
        assert count_traces(app) == len(ACTIVITIES)


class TestRunningItAgain:
    def test_second_import_adds_nothing(self, app, logged_in):
        logged_in.post(SYNC)

        response = logged_in.post(SYNC)

        assert response.get_json() == {"imported": 0}
        assert count_traces(app) == len(ACTIVITIES)

    def test_first_import_starts_at_1970_then_at_the_latest_trace(self, logged_in, monkeypatch):
        calls = spy_on_list_activities(monkeypatch)

        logged_in.post(SYNC)
        assert calls[0]["after"] == datetime(1970, 1, 1, tzinfo=timezone.utc)

        calls.clear()
        logged_in.post(SYNC)
        assert calls[0]["after"] == max(datetime.fromisoformat(a["start_date"]) for a in ACTIVITIES)

    def test_upsert_updates_an_existing_trace(self, app, logged_in, monkeypatch):
        logged_in.post(SYNC)
        renamed = {**ACTIVITIES[0], "name": "Nouveau nom"}
        monkeypatch.setattr(
            strava.client, "list_activities", lambda token, page, **kwargs: [renamed] if page == 1 else []
        )

        response = logged_in.post(SYNC)

        assert response.status_code == 200
        assert count_traces(app) == len(ACTIVITIES)
        assert get_trace(app, renamed["id"]).name == "Nouveau nom"


class TestToken:
    def test_refreshes_an_expired_token_before_calling_strava(self, app, logged_in, monkeypatch):
        with app.app_context():
            athlete = db.session.get(Athlete, FAKE_ATHLETE_ID)
            athlete.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
            db.session.commit()
        calls = spy_on_list_activities(monkeypatch)

        logged_in.post(SYNC)

        assert calls[0]["access_token"] == "fake-access-2"
        with app.app_context():
            athlete = db.session.get(Athlete, FAKE_ATHLETE_ID)
            assert athlete.refresh_token == "fake-refresh-2"
            assert athlete.expires_at > datetime.now(timezone.utc)

    def test_keeps_a_valid_token(self, logged_in, monkeypatch):
        calls = spy_on_list_activities(monkeypatch)

        logged_in.post(SYNC)

        assert calls[0]["access_token"] == "fake-access-1"


class TestLock:
    def test_returns_409_when_an_import_is_already_running(self, app, logged_in):
        redis.client.set(LOCK, "1", ex=60)

        response = logged_in.post(SYNC)

        assert response.status_code == 409
        assert count_traces(app) == 0
        assert redis.client.exists(LOCK)  # le verrou de l'autre import n'est pas supprimé

    def test_is_released_after_a_successful_import(self, logged_in):
        logged_in.post(SYNC)

        assert not redis.client.exists(LOCK)


class TestStravaErrors:
    @pytest.mark.parametrize(
        ("error", "status"), [(StravaUnauthorized, 401), (StravaRateLimited, 429), (StravaError, 502)]
    )
    def test_translates_the_error_and_releases_the_lock(self, logged_in, monkeypatch, error, status):
        def fail(*args, **kwargs):
            raise error()

        monkeypatch.setattr(strava.client, "list_activities", fail)

        response = logged_in.post(SYNC)

        assert response.status_code == status
        assert not redis.client.exists(LOCK)

    def test_unauthorized_closes_the_session(self, logged_in, monkeypatch):
        def fail(*args, **kwargs):
            raise StravaUnauthorized()

        monkeypatch.setattr(strava.client, "list_activities", fail)

        logged_in.post(SYNC)

        assert logged_in.get("/api/me").status_code == 401

    def test_keeps_the_pages_already_imported_and_resumes_after_them(self, app, logged_in, monkeypatch):
        monkeypatch.setattr(sync, "PER_PAGE", 20)
        real = strava.client.list_activities

        def fail_on_page_two(access_token, page, per_page, after=None):
            if page == 2:
                raise StravaRateLimited()
            return real(access_token, page=page, per_page=per_page, after=after)

        with monkeypatch.context() as broken:
            broken.setattr(strava.client, "list_activities", fail_on_page_two)
            assert logged_in.post(SYNC).status_code == 429

        assert count_traces(app) == 20
        assert logged_in.post(SYNC).get_json() == {"imported": len(ACTIVITIES) - 20}
        assert count_traces(app) == len(ACTIVITIES)
