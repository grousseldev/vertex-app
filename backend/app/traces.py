from flask import Blueprint, abort, current_app, g, json, request, session
from redis import RedisError

from app.auth import login_required
from app.extensions import db, redis
from app.models import Trace
from app.strava.errors import StravaError, StravaRateLimited, StravaUnauthorized
from app.strava.sync import import_traces

bp = Blueprint("traces", __name__, url_prefix="/api/traces")


@bp.post("/sync")
@login_required
def sync():
    key = f"sync:lock:{g.athlete.id}"
    if not redis.client.set(key, "1", nx=True, ex=600):
        abort(409, "import déjà en cours")
    try:
        total = import_traces(g.athlete)
        return {"imported": total}, 200
    except StravaUnauthorized:
        session.clear()
        abort(401, "reconnecte-toi à Strava")
    except StravaRateLimited:
        abort(429, "quota Strava atteint, réessaie plus tard")
    except StravaError:
        current_app.logger.exception("import impossible")
        abort(502, "Strava indisponible")
    finally:
        # L'import est terminé : une panne Redis ici ne doit pas le transformer en erreur 500.
        try:
            redis.client.incr(version_key(g.athlete.id))
            redis.client.delete(key)  # libère même en cas d'erreur
        except RedisError:
            current_app.logger.warning("cache non invalidé, verrou non libéré", exc_info=True)


@bp.get("")
@login_required
def get_traces():
    try:
        page = int(request.args.get("page", 1))
        if not page >= 1:
            raise ValueError()
    except ValueError:
        abort(400, "Invalid 'page' value")
    try:
        size = int(request.args.get("size", 20))
        if not 1 <= size <= 100:
            raise ValueError()
    except ValueError:
        abort(400, "Invalid 'size' value")

    # Le cache est facultatif : si Redis tombe, on répond depuis Postgres.
    redis_key = None
    try:
        version = int(redis.client.get(version_key(g.athlete.id)) or 0)
        redis_key = f"traces:{g.athlete.id}:v{version}:{page}:{size}"
        cached = redis.client.get(redis_key)
        if cached:
            return json.loads(cached), 200
    except RedisError:
        current_app.logger.warning("lecture du cache impossible", exc_info=True)
        redis_key = None  # Redis ne répond pas : inutile d'essayer d'y écrire
    query = db.select(Trace).where(Trace.athlete_id == g.athlete.id).order_by(Trace.start_date.desc(), Trace.id.desc())
    pagination = db.paginate(query, page=page, per_page=size, error_out=False)
    response = {
        "items": [to_dict(i) for i in pagination.items],
        "page": pagination.page,
        "size": pagination.per_page,
        "total": pagination.total,
    }
    if redis_key:
        try:
            redis.client.set(redis_key, json.dumps(response), ex=300)
        except RedisError:
            current_app.logger.warning("écriture du cache impossible", exc_info=True)
    return response, 200


def version_key(athlete_id: int) -> str:
    return f"traces:version:{athlete_id}"


def to_dict(trace: Trace):
    return {
        "id": trace.id,
        "name": trace.name,
        "sportType": trace.sport_type,
        "distanceM": trace.distance_m,
        "movingTimeS": trace.moving_time_s,
        "elevationGainM": trace.elevation_gain_m,
        "startDate": trace.start_date.isoformat(),
        "polyline": trace.polyline,
    }
