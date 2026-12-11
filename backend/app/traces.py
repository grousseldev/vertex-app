from flask import Blueprint, abort, current_app, g, session

from app.auth import login_required
from app.extensions import redis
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
        redis.client.delete(key)  # libère même en cas d'erreur
