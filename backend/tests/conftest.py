import pytest

from app import create_app


@pytest.fixture
def app():
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test_secret_key",
            "SQLALCHEMY_DATABASE_URI": "postgresql+psycopg://traces:traces@localhost:5433/traces_test",
            "REDIS_URL": "redis://localhost:6379/1",
        }
    )

    @app.route("/boom")
    def boom():
        raise RuntimeError()

    return app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def client_no_propagation(app):
    app.config["PROPAGATE_EXCEPTIONS"] = False
    return app.test_client()
