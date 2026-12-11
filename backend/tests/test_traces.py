"""Tests de GET /api/traces : pagination, isolation et cache.

Il faut Postgres et Redis (docker compose up -d).
"""

from datetime import datetime, timezone

import pytest
from redis import Redis, RedisError

from app.extensions import db, redis
from app.models import Athlete, Trace
from app.strava.errors import StravaError
from app.strava.fake import ACTIVITIES, FAKE_ATHLETE_ID

TRACES = "/api/traces"
SYNC = "/api/traces/sync"
LOGIN = "/api/auth/strava/login"
CACHE_KEYS = f"traces:{FAKE_ATHLETE_ID}:v*"
OTHER_ATHLETE_ID = 999

# Les identifiants des activités simulées, de la plus récente à la plus ancienne.
EXPECTED_IDS = [a["id"] for a in sorted(ACTIVITIES, key=lambda a: a["start_date"], reverse=True)]


@pytest.fixture
def logged_in(app, client, database):
    """Athlète connecté, sans aucune trace importée."""
    # flushdb efface toute la base Redis : on refuse de le faire ailleurs que sur celle de test.
    assert app.config["REDIS_URL"].endswith("/1")
    redis.client.flushdb()
    client.get(LOGIN)
    yield client
    redis.client.flushdb()


@pytest.fixture
def synced(logged_in):
    """Athlète connecté, avec toutes les activités simulées importées."""
    assert logged_in.post(SYNC).status_code == 200
    return logged_in


def ids(response):
    return [item["id"] for item in response.get_json()["items"]]


def add_trace(app, trace_id, athlete_id=FAKE_ATHLETE_ID):
    with app.app_context():
        db.session.add(
            Trace(
                id=trace_id,
                athlete_id=athlete_id,
                name="Trace ajoutée à la main",
                sport_type="Run",
                distance_m=1000.0,
                elevation_gain_m=10.0,
                moving_time_s=300,
                start_date=datetime(2030, 1, 1, tzinfo=timezone.utc),  # la plus récente de toutes
                polyline=None,
            )
        )
        db.session.commit()


def add_other_athlete(app):
    with app.app_context():
        db.session.add(
            Athlete(
                id=OTHER_ATHLETE_ID,
                firstname="Alix",
                access_token="a",
                refresh_token="r",
                expires_at=datetime(2030, 1, 1, tzinfo=timezone.utc),
            )
        )
        db.session.commit()


def login_as(client, athlete_id):
    with client.session_transaction() as session:
        session["athlete_id"] = athlete_id


def test_traces_without_session(client):
    assert client.get(TRACES).status_code == 401


def test_no_trace(logged_in):
    response = logged_in.get(TRACES)

    assert response.status_code == 200
    assert response.get_json() == {"items": [], "page": 1, "size": 20, "total": 0}


def test_item_follows_contract(synced):
    item = synced.get(TRACES).get_json()["items"][0]
    source = next(a for a in ACTIVITIES if a["id"] == item["id"])

    assert set(item) == {
        "id",
        "name",
        "sportType",
        "distanceM",
        "movingTimeS",
        "elevationGainM",
        "startDate",
        "polyline",
    }
    assert item["name"] == source["name"]
    assert item["sportType"] == source["sport_type"]
    assert item["distanceM"] == source["distance"]
    assert item["movingTimeS"] == source["moving_time"]
    assert item["elevationGainM"] == source["total_elevation_gain"]
    start_date = datetime.fromisoformat(item["startDate"])
    assert start_date.tzinfo is not None
    assert start_date == datetime.fromisoformat(source["start_date"])


def test_default_page_is_the_20_most_recent(synced):
    response = synced.get(TRACES)

    assert ids(response) == EXPECTED_IDS[:20]
    assert response.get_json()["total"] == len(ACTIVITIES)


def test_pages_cover_every_trace_once(synced):
    pages = [synced.get(f"{TRACES}?page={page}&size=20") for page in (1, 2, 3)]

    assert [len(ids(page)) for page in pages] == [20, 20, len(ACTIVITIES) - 40]
    assert [trace_id for page in pages for trace_id in ids(page)] == EXPECTED_IDS
    assert pages[1].get_json()["page"] == 2


def test_page_after_the_last_one_is_empty(synced):
    response = synced.get(f"{TRACES}?page=99")

    assert response.status_code == 200
    assert response.get_json() == {"items": [], "page": 99, "size": 20, "total": len(ACTIVITIES)}


@pytest.mark.parametrize("size", [1, 100])
def test_size_bounds_are_accepted(synced, size):
    response = synced.get(f"{TRACES}?size={size}")

    assert response.status_code == 200
    assert response.get_json()["size"] == size


@pytest.mark.parametrize("query", ["page=0", "page=-1", "page=abc", "page=", "size=0", "size=101", "size=1.5"])
def test_invalid_parameters(logged_in, query):
    assert logged_in.get(f"{TRACES}?{query}").status_code == 400


def test_athlete_only_sees_own_traces(app, synced):
    add_other_athlete(app)
    add_trace(app, 1, athlete_id=OTHER_ATHLETE_ID)
    mine = synced.get(f"{TRACES}?size=100")  # mis en cache pour le premier athlète

    login_as(synced, OTHER_ATHLETE_ID)
    theirs = synced.get(f"{TRACES}?size=100")

    assert ids(mine) == EXPECTED_IDS
    assert ids(theirs) == [1]
    assert theirs.get_json()["total"] == 1


def test_athlete_in_query_string_is_ignored(app, synced):
    add_other_athlete(app)
    add_trace(app, 1, athlete_id=OTHER_ATHLETE_ID)

    response = synced.get(f"{TRACES}?athlete_id={OTHER_ATHLETE_ID}&athleteId={OTHER_ATHLETE_ID}")

    assert ids(response) == EXPECTED_IDS[:20]


def test_second_call_is_served_from_cache(app, synced):
    first = synced.get(TRACES)
    add_trace(app, 1)  # écrit directement en base : le cache n'est pas invalidé

    second = synced.get(TRACES)

    assert second.is_json
    assert second.get_json() == first.get_json()


def test_cache_expires_after_5_minutes(synced):
    synced.get(TRACES)

    [key] = redis.client.keys(CACHE_KEYS)
    assert 0 < redis.client.ttl(key) <= 300


def test_import_invalidates_cache(logged_in):
    assert logged_in.get(TRACES).get_json()["total"] == 0

    logged_in.post(SYNC)

    assert logged_in.get(TRACES).get_json()["total"] == len(ACTIVITIES)


def test_failed_import_invalidates_cache(app, logged_in, monkeypatch):
    def partial_import(athlete):
        add_trace(app, 1)  # une première page est enregistrée, puis Strava tombe
        raise StravaError()

    monkeypatch.setattr("app.traces.import_traces", partial_import)
    assert logged_in.get(TRACES).get_json()["total"] == 0

    assert logged_in.post(SYNC).status_code == 502

    assert logged_in.get(TRACES).get_json()["total"] == 1


def test_redis_down(synced, monkeypatch):
    dead = Redis.from_url("redis://localhost:1/0", socket_connect_timeout=1, socket_timeout=1)
    monkeypatch.setattr(redis, "client", dead)

    response = synced.get(TRACES)

    assert response.status_code == 200
    assert ids(response) == EXPECTED_IDS[:20]


def fail(*args, **kwargs):
    raise RedisError("panne simulée")


def test_cache_write_failure(synced, monkeypatch):
    monkeypatch.setattr(redis.client, "set", fail)

    response = synced.get(TRACES)

    assert response.status_code == 200
    assert ids(response) == EXPECTED_IDS[:20]


def test_invalidation_failure_keeps_import_successful(logged_in, monkeypatch):
    monkeypatch.setattr(redis.client, "incr", fail)

    response = logged_in.post(SYNC)

    assert response.status_code == 200
    assert response.get_json() == {"imported": len(ACTIVITIES)}
