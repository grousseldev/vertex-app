import os

from flask import Flask


class Config:
    SECRET_KEY: str
    SQLALCHEMY_DATABASE_URI: str

    def __init__(self):
        try:
            self.SECRET_KEY = os.environ["SECRET_KEY"]
        except KeyError:
            self.SECRET_KEY = ""
        try:
            self.SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]
        except KeyError:
            self.SQLALCHEMY_DATABASE_URI = ""
        try:
            self.REDIS_URL = os.environ["REDIS_URL"]
        except KeyError:
            self.REDIS_URL = ""

    @staticmethod
    def check(app: Flask):
        if not app.config.get("SECRET_KEY"):
            raise RuntimeError("'SECRET_KEY' conf variable is undefined")
        if not app.config.get("SQLALCHEMY_DATABASE_URI"):
            raise RuntimeError("'DATABASE_URL' conf variable is undefined")
        if not app.config.get("REDIS_URL"):
            raise RuntimeError("'REDIS_URL' conf variable is undefined")
