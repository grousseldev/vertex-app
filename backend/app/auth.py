import secrets
from functools import wraps
from urllib.parse import urlencode

from flask import Blueprint, abort, current_app, g, redirect, request, session

from app.extensions import db, redis, strava
from app.models import Athlete
from app.strava.errors import StravaError

bp = Blueprint("auth", __name__, url_prefix="/api/auth")

AUTHORIZE_URL = "https://www.strava.com/oauth/authorize"


@bp.get("/strava/login")
def login():
    if current_app.config["STRAVA_FAKE"]:
        _open_session(strava.client.exchange_code("fake-code"))
        return redirect("/")

    state = secrets.token_urlsafe(32)
    redis.client.set(f"oauth:state:{state}", "1", ex=600)
    params = {
        "client_id": current_app.config["STRAVA_CLIENT_ID"],
        "redirect_uri": f"{current_app.config['PUBLIC_URL']}/api/auth/strava/callback",
        "response_type": "code",
        "scope": "activity:read_all",
        "state": state,
    }
    return redirect(f"{AUTHORIZE_URL}?{urlencode(params)}")


@bp.get("/strava/callback")
def callback():
    state = request.args.get("state", "")
    if not redis.client.getdel(f"oauth:state:{state}"):
        abort(400, "invalid or expired state")
    if request.args.get("error"):
        abort(403, "access forbidden")
    if "activity:read_all" not in request.args.get("scope", "").split(","):
        abort(400, "access to activities is required")
    code = request.args.get("code")
    if not code:
        abort(400, "missing code")
    try:
        auth = strava.client.exchange_code(code)
    except StravaError:
        current_app.logger.exception("code exchange impossible")
        abort(502, "Strava unavailable or code has been refused")
    _open_session(auth)
    return redirect("/")


@bp.post("/logout")
def logout():
    session.clear()
    return "", 204


def _open_session(auth):
    db.session.merge(
        Athlete(
            id=auth.athlete_id,
            firstname=auth.firstname,
            access_token=auth.tokens.access_token,
            refresh_token=auth.tokens.refresh_token,
            expires_at=auth.tokens.expires_at,
        )
    )
    db.session.commit()
    session.clear()
    session["athlete_id"] = auth.athlete_id


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        athlete_id = session.get("athlete_id")
        if athlete_id is None:
            abort(401)
        athlete = db.session.get(Athlete, athlete_id)
        if athlete is None:  # athlète supprimé depuis la connexion
            session.clear()
            abort(401)
        g.athlete = athlete  # disponible dans la route, le temps de la requête
        return view(*args, **kwargs)

    return wrapped
