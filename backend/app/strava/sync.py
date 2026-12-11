from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from app.extensions import db, strava
from app.models import Athlete, Trace
from app.strava.tokens import get_access_token

PER_PAGE = 20


def import_traces(athlete: Athlete) -> int:
    access_token = get_access_token(athlete)
    last = db.session.scalar(select(func.max(Trace.start_date)).where(Trace.athlete_id == athlete.id))
    after = last or datetime(1970, 1, 1, tzinfo=timezone.utc)
    page = 1
    total = 0
    while True:
        activities = strava.client.list_activities(access_token, page=page, per_page=PER_PAGE, after=after)
        if not activities:
            break
        rows = [to_row(a, athlete.id) for a in activities]
        stmt = insert(Trace).values(rows)
        stmt = stmt.on_conflict_do_update(
            index_elements=[Trace.id],
            set_={column: stmt.excluded[column] for column in rows[0] if column != "id"},
        )
        db.session.execute(stmt)
        db.session.commit()
        total += len(activities)
        page += 1
    return total


def to_row(activity: dict, athlete_id: int) -> dict:
    return {
        "id": activity["id"],
        "athlete_id": athlete_id,
        "name": activity["name"],
        "sport_type": activity["sport_type"],
        "distance_m": activity["distance"],
        "elevation_gain_m": activity["total_elevation_gain"],
        "moving_time_s": activity["moving_time"],
        "start_date": datetime.fromisoformat(activity["start_date"]),
        "polyline": activity["map"]["summary_polyline"] or None,  # "" devient NULL
    }
