from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from redis import Redis
from sqlalchemy.orm import DeclarativeBase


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


db = SQLAlchemy(model_class=Base)
migrate = Migrate()

redis = RedisExtension()
