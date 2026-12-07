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


def make_app(**config):
    app = Flask(__name__)
    app.config.update(config)
    return app


def test_check_passes_when_secret_key_is_set():
    Config.check(make_app(SECRET_KEY="my_secret"))


def test_check_fails_when_secret_key_is_missing():
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        Config.check(make_app())


def test_check_fails_when_secret_key_is_empty():
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        Config.check(make_app(SECRET_KEY=""))
