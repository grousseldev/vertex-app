import os

from flask import Flask


class Config:
    def __init__(self):
        self.SECRET_KEY = os.environ.get("SECRET_KEY", "")
        self.SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "")
        self.REDIS_URL = os.environ.get("REDIS_URL", "")
        self.STRAVA_FAKE = os.environ.get("STRAVA_FAKE") == "1"
        self.STRAVA_CLIENT_ID = os.environ.get("STRAVA_CLIENT_ID", "")
        self.STRAVA_CLIENT_SECRET = os.environ.get("STRAVA_CLIENT_SECRET", "")
        self.STRAVA_API_BASE_URL = os.environ.get("STRAVA_API_BASE_URL", "https://www.strava.com/api/v3")
        self.PUBLIC_URL = os.environ.get("PUBLIC_URL", "http://localhost:5001")
        self.SESSION_COOKIE_HTTPONLY = True
        self.SESSION_COOKIE_SAMESITE = "Lax"
        self.SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE") == "1"

    @staticmethod
    def check(app: Flask):
        if not app.config.get("SECRET_KEY"):
            raise RuntimeError("'SECRET_KEY' conf variable is undefined")
        if not app.config.get("SQLALCHEMY_DATABASE_URI"):
            raise RuntimeError("'DATABASE_URL' conf variable is undefined")
        if not app.config.get("REDIS_URL"):
            raise RuntimeError("'REDIS_URL' conf variable is undefined")
        if app.config.get("STRAVA_FAKE") is False:
            if not app.config.get("STRAVA_CLIENT_ID"):
                raise RuntimeError("'STRAVA_CLIENT_ID' conf variable is undefined")
            if not app.config.get("STRAVA_CLIENT_SECRET"):
                raise RuntimeError("'STRAVA_CLIENT_SECRET' conf variable is undefined")
