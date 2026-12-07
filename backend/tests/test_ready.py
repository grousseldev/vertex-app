"""Tests de GET /api/ready (TDD : écrits avant l'implémentation).

Les dépendances sont simulées au niveau des bibliothèques (redis-py et SQLAlchemy),
pour ne pas dépendre de la façon dont la route est codée ni de services lancés.
"""

from unittest.mock import MagicMock

import pytest
import redis
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session


@pytest.fixture
def postgres_up(monkeypatch):
    monkeypatch.setattr(Session, "execute", lambda self, *args, **kwargs: MagicMock())


@pytest.fixture
def postgres_down(monkeypatch):
    def fail(self, *args, **kwargs):
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    monkeypatch.setattr(Session, "execute", fail)


@pytest.fixture
def redis_up(monkeypatch):
    monkeypatch.setattr(redis.Redis, "ping", lambda self, **kwargs: True)


@pytest.fixture
def redis_down(monkeypatch):
    def fail(self, **kwargs):
        raise redis.ConnectionError("connection refused")

    monkeypatch.setattr(redis.Redis, "ping", fail)


def test_ready_returns_200_when_postgres_and_redis_are_up(client, postgres_up, redis_up):
    response = client.get("/api/ready")

    assert response.status_code == 200


def test_ready_returns_503_when_redis_is_down(client, postgres_up, redis_down):
    response = client.get("/api/ready")

    assert response.status_code == 503


def test_ready_returns_503_when_postgres_is_down(client, postgres_down, redis_up):
    response = client.get("/api/ready")

    assert response.status_code == 503


def test_ready_returns_503_when_both_are_down(client, postgres_down, redis_down):
    response = client.get("/api/ready")

    assert response.status_code == 503


def test_ready_returns_json(client, postgres_up, redis_up):
    response = client.get("/api/ready")

    assert response.get_json() is not None


def test_ready_returns_json_when_unavailable(client, postgres_down, redis_down):
    response = client.get("/api/ready")

    assert response.get_json() is not None


def test_ready_does_not_leak_to_500_on_redis_timeout(client, postgres_up, monkeypatch):
    def timeout(self, **kwargs):
        raise redis.TimeoutError("timed out")

    monkeypatch.setattr(redis.Redis, "ping", timeout)

    response = client.get("/api/ready")

    assert response.status_code == 503
