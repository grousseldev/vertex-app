from flask import Blueprint, current_app
from redis import RedisError
from sqlalchemy import text

from app.extensions import db, redis

bp = Blueprint("health", __name__, url_prefix="/api")


@bp.get("/health")
def health():
    return {"status": "ok"}


@bp.get("/ready")
def ready():
    checks = {"postgres": _check_postgres(), "redis": _check_redis()}
    status = 200 if all(checks.values()) else 503
    return {"status": "ok" if status == 200 else "unavailable", "checks": checks}, status


def _check_postgres():
    try:
        db.session.execute(text("SELECT 1"))
        return True
    except Exception:
        current_app.logger.exception("Postgres unreacheable")
        return False


def _check_redis():
    try:
        return redis.client.ping()
    except RedisError:
        current_app.logger.exception("Redis unreacheable")
        return False
