import pytest

from app import create_app
from app.extensions import db

# Tout ce qui dépend du .env local est fixé ici, pour que les tests donnent le même résultat partout.
TEST_CONFIG = {
    "TESTING": True,
    "SECRET_KEY": "test_secret_key",
    "SQLALCHEMY_DATABASE_URI": "postgresql+psycopg://traces:traces@localhost:5440/traces_test",
    "REDIS_URL": "redis://localhost:6379/1",
    "STRAVA_FAKE": True,
    "STRAVA_CLIENT_ID": "test-client-id",
    "STRAVA_CLIENT_SECRET": "test-client-secret",
    "PUBLIC_URL": "http://localhost:5001",
    "SESSION_COOKIE_SECURE": False,
}


@pytest.fixture
def app():
    app = create_app(TEST_CONFIG)

    @app.route("/boom")
    def boom():
        raise RuntimeError()

    return app


@pytest.fixture
def database(app):
    """Tables vides pour un test. À demander seulement quand la route touche la base."""
    # drop_all efface tout : on refuse de le faire ailleurs que sur la base de test.
    assert app.config["SQLALCHEMY_DATABASE_URI"].endswith("_test")
    with app.app_context():
        db.drop_all()
        db.create_all()
    yield
    with app.app_context():
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def client_no_propagation(app):
    app.config["PROPAGATE_EXCEPTIONS"] = False
    return app.test_client()
