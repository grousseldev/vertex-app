from datetime import datetime, timedelta, timezone

from app.extensions import db, strava
from app.models import Athlete

REFRESH_MARGIN = timedelta(minutes=5)


def get_access_token(athlete: Athlete) -> str:
    if athlete.expires_at - datetime.now(timezone.utc) < REFRESH_MARGIN:
        tokens = strava.client.refresh(athlete.refresh_token)
        athlete.access_token = tokens.access_token
        athlete.refresh_token = tokens.refresh_token
        athlete.expires_at = tokens.expires_at
        db.session.commit()
    return athlete.access_token
