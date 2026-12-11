from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from redis import Redis
from sqlalchemy.orm import DeclarativeBase

from app.strava.client import StravaClient
from app.strava.fake import FakeStravaClient


class Base(DeclarativeBase):
    pass


class RedisExtension:
    client: Redis

    def init_app(self, app: Flask):
        self.client = Redis.from_url(
            app.config["REDIS_URL"],
            socket_connect_timeout=1,
            socket_timeout=1,
        )


class StravaExtension:
    client: StravaClient | FakeStravaClient

    def init_app(self, app: Flask):
        if app.config["STRAVA_FAKE"]:
            self.client = FakeStravaClient()
        else:
            self.client = StravaClient(
                app.config["STRAVA_CLIENT_ID"],
                app.config["STRAVA_CLIENT_SECRET"],
                app.config["STRAVA_API_BASE_URL"],
            )


db = SQLAlchemy(model_class=Base)
migrate = Migrate()

redis = RedisExtension()

strava = StravaExtension()
