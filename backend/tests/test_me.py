"""Tests de /api/me et /api/auth/logout (chemins du contrat de la leçon 4)."""

from app.extensions import db
from app.models import Athlete
from app.strava.fake import FAKE_ATHLETE_ID, FAKE_FIRSTNAME

ME = "/api/me"
LOGIN = "/api/auth/strava/login"
LOGOUT = "/api/auth/logout"


def set_session(client, athlete_id):
    with client.session_transaction() as session:
        session["athlete_id"] = athlete_id


def test_me_returns_401_without_session(client):
    response = client.get(ME)

    assert response.status_code == 401
    assert response.get_json() is not None


def test_me_returns_the_logged_in_athlete(client, database):
    client.get(LOGIN)

    response = client.get(ME)

    assert response.status_code == 200
    assert response.get_json() == {"athleteId": FAKE_ATHLETE_ID, "firstname": FAKE_FIRSTNAME}


def test_me_returns_401_and_clears_session_when_athlete_no_longer_exists(app, client, database):
    client.get(LOGIN)
    with app.app_context():
        db.session.delete(db.session.get(Athlete, FAKE_ATHLETE_ID))
        db.session.commit()

    response = client.get(ME)

    assert response.status_code == 401
    with client.session_transaction() as session:
        assert "athlete_id" not in session


def test_logout_returns_204_with_empty_body(client):
    set_session(client, FAKE_ATHLETE_ID)

    response = client.post(LOGOUT)

    assert response.status_code == 204
    assert response.data == b""


def test_logout_closes_the_session(client, database):
    client.get(LOGIN)

    client.post(LOGOUT)

    assert client.get(ME).status_code == 401


def test_logout_without_session_returns_204(client):
    assert client.post(LOGOUT).status_code == 204
