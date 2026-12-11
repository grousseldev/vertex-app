"""Tests de la connexion Strava : /api/auth/strava/login et /api/auth/strava/callback.

Aucun appel à Strava. Il faut Postgres et Redis (docker compose up -d).
"""

from urllib.parse import parse_qs, urlsplit

import pytest

from app import create_app
from app.extensions import db, redis, strava
from app.models import Athlete
from app.strava.errors import StravaError, StravaRateLimited
from app.strava.fake import FAKE_ATHLETE_ID, FAKE_FIRSTNAME
from tests.conftest import TEST_CONFIG

LOGIN = "/api/auth/strava/login"
CALLBACK = "/api/auth/strava/callback"
SCOPE = "read,activity:read_all"


@pytest.fixture
def real_app():
    """Mode réel : seule la redirection est testée, rien ne part vers Strava."""
    return create_app({**TEST_CONFIG, "STRAVA_FAKE": False})


@pytest.fixture
def state(app):
    redis.client.set("oauth:state:test-state", "1", ex=60)
    yield "test-state"
    redis.client.delete("oauth:state:test-state")


def callback(client, **params):
    return client.get(CALLBACK, query_string=params)


def logged_athlete_id(client):
    with client.session_transaction() as session:
        return session.get("athlete_id")


class TestFakeLogin:
    def test_redirects_to_root_and_opens_session(self, client, database):
        response = client.get(LOGIN)

        assert response.status_code == 302
        assert response.headers["Location"] == "/"
        assert logged_athlete_id(client) == FAKE_ATHLETE_ID

    def test_saves_the_athlete(self, app, client, database):
        client.get(LOGIN)

        with app.app_context():
            athlete = db.session.get(Athlete, FAKE_ATHLETE_ID)
            assert athlete.firstname == FAKE_FIRSTNAME
            assert athlete.access_token == "fake-access-1"
            assert athlete.refresh_token == "fake-refresh-1"

    def test_twice_does_not_duplicate_the_athlete(self, app, client, database):
        client.get(LOGIN)
        response = client.get(LOGIN)

        assert response.status_code == 302
        with app.app_context():
            assert db.session.query(Athlete).count() == 1

    def test_session_cookie_is_http_only_and_lax(self, client, database):
        cookie = client.get(LOGIN).headers["Set-Cookie"]

        assert "HttpOnly" in cookie
        assert "SameSite=Lax" in cookie
        assert "Secure" not in cookie

    def test_session_cookie_is_secure_when_configured(self, app, client, database):
        app.config["SESSION_COOKIE_SECURE"] = True

        assert "Secure" in client.get(LOGIN).headers["Set-Cookie"]


class TestRealLogin:
    def test_redirects_to_strava_with_expected_parameters(self, real_app):
        response = real_app.test_client().get(LOGIN)

        assert response.status_code == 302
        url = urlsplit(response.headers["Location"])
        assert f"{url.scheme}://{url.netloc}{url.path}" == "https://www.strava.com/oauth/authorize"
        params = parse_qs(url.query)
        assert params["client_id"] == ["test-client-id"]
        assert params["redirect_uri"] == ["http://localhost:5001/api/auth/strava/callback"]
        assert params["response_type"] == ["code"]
        assert params["scope"] == ["activity:read_all"]
        assert "client_secret" not in params

    def test_stores_the_state_for_ten_minutes(self, real_app):
        response = real_app.test_client().get(LOGIN)

        state = parse_qs(urlsplit(response.headers["Location"]).query)["state"][0]
        assert 0 < redis.client.ttl(f"oauth:state:{state}") <= 600
        redis.client.delete(f"oauth:state:{state}")

    def test_generates_a_new_state_each_time(self, real_app):
        client = real_app.test_client()
        states = [parse_qs(urlsplit(client.get(LOGIN).headers["Location"]).query)["state"][0] for _ in range(2)]

        assert states[0] != states[1]
        redis.client.delete(*(f"oauth:state:{s}" for s in states))


class TestCallback:
    def test_valid_callback_opens_session_and_saves_athlete(self, app, client, database, state):
        response = callback(client, state=state, code="abc", scope=SCOPE)

        assert response.status_code == 302
        assert response.headers["Location"] == "/"
        assert logged_athlete_id(client) == FAKE_ATHLETE_ID
        with app.app_context():
            assert db.session.get(Athlete, FAKE_ATHLETE_ID) is not None

    def test_state_can_only_be_used_once(self, client, database, state):
        callback(client, state=state, code="abc", scope=SCOPE)

        response = callback(client, state=state, code="abc", scope=SCOPE)

        assert response.status_code == 400

    @pytest.mark.parametrize("params", [{}, {"state": "unknown"}])
    def test_rejects_missing_or_unknown_state(self, client, params):
        response = callback(client, code="abc", scope=SCOPE, **params)

        assert response.status_code == 400
        assert logged_athlete_id(client) is None

    def test_rejects_when_user_denies_access(self, client, state):
        response = callback(client, state=state, error="access_denied")

        assert response.status_code == 403
        assert logged_athlete_id(client) is None

    @pytest.mark.parametrize("scope", ["", "read", "read,activity:read"])
    def test_rejects_insufficient_scope(self, client, state, scope):
        response = callback(client, state=state, code="abc", scope=scope)

        assert response.status_code == 400
        assert logged_athlete_id(client) is None

    def test_rejects_missing_code(self, client, state):
        response = callback(client, state=state, scope=SCOPE)

        assert response.status_code == 400
        assert logged_athlete_id(client) is None

    @pytest.mark.parametrize("error", [StravaError, StravaRateLimited])
    def test_returns_502_when_strava_fails(self, client, state, monkeypatch, error):
        def fail(code):
            raise error()

        monkeypatch.setattr(strava.client, "exchange_code", fail)

        response = callback(client, state=state, code="abc", scope=SCOPE)

        assert response.status_code == 502
        assert logged_athlete_id(client) is None
