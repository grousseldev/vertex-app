import pytest
from flask import Flask

from app.config import Config


def test_config_reads_secret_key_from_environment(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "my_secret")

    assert Config().SECRET_KEY == "my_secret"


def test_config_fails_when_secret_key_is_missing(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)

    assert Config().SECRET_KEY == ""


def test_config_fails_when_secret_key_is_empty(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "")

    assert Config().SECRET_KEY == ""


def test_config_reads_database_url_from_environment(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@localhost/db")

    assert Config().SQLALCHEMY_DATABASE_URI == "postgresql+psycopg://u:p@localhost/db"


def test_config_database_url_is_empty_when_missing(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    assert Config().SQLALCHEMY_DATABASE_URI == ""


def test_config_reads_redis_url_from_environment(monkeypatch):
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")

    assert Config().REDIS_URL == "redis://localhost:6379/0"


def test_config_redis_url_is_empty_when_missing(monkeypatch):
    monkeypatch.delenv("REDIS_URL", raising=False)

    assert Config().REDIS_URL == ""


def test_config_redis_url_is_empty_when_empty(monkeypatch):
    monkeypatch.setenv("REDIS_URL", "")

    assert Config().REDIS_URL == ""


VALID = {"SECRET_KEY": "my_secret", "SQLALCHEMY_DATABASE_URI": "test_db", "REDIS_URL": "redis://localhost:6379/0"}


def make_app(**overrides):
    app = Flask(__name__)
    app.config.update({**VALID, **overrides})
    return app


def make_app_without(key):
    app = make_app()
    app.config.pop(key, None)
    return app


def test_check_passes_required_vars_are_set():
    Config.check(make_app())


@pytest.mark.parametrize(
    ("key", "name"),
    [("SECRET_KEY", "SECRET_KEY"), ("SQLALCHEMY_DATABASE_URI", "DATABASE_URL"), ("REDIS_URL", "REDIS_URL")],
)
class TestCheckFails:
    def test_when_missing(self, key, name):
        with pytest.raises(RuntimeError, match=name):
            Config.check(make_app_without(key))

    def test_when_empty(self, key, name):
        with pytest.raises(RuntimeError, match=name):
            Config.check(make_app(**{key: ""}))
