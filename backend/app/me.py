from flask import Blueprint, g

from app.auth import login_required

bp = Blueprint("me", __name__, url_prefix="/api")


@bp.get("/me")
@login_required
def me():
    return {"athleteId": g.athlete.id, "firstname": g.athlete.firstname}
