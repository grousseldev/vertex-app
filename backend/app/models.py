from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Double, ForeignKey, Index, Integer, Text, desc
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import Base


class Athlete(Base):
    __tablename__ = "athlete"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    firstname: Mapped[str] = mapped_column(Text)
    access_token: Mapped[str] = mapped_column(Text)
    refresh_token: Mapped[str] = mapped_column(Text)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Trace(Base):
    __tablename__ = "trace"
    __table_args__ = (Index("ix_trace_athlete_id_start_date", "athlete_id", desc("start_date")),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    athlete_id: Mapped[int] = mapped_column(ForeignKey("athlete.id"))
    name: Mapped[str] = mapped_column(Text)
    sport_type: Mapped[str] = mapped_column(Text)
    distance_m: Mapped[float] = mapped_column(Double)
    elevation_gain_m: Mapped[float] = mapped_column(Double)
    moving_time_s: Mapped[int] = mapped_column(Integer)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    polyline: Mapped[str | None] = mapped_column(Text, nullable=True)
