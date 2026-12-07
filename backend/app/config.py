import os

from flask import Flask


class Config:
    SECRET_KEY: str

    def __init__(self):
        try:
            self.SECRET_KEY = os.environ["SECRET_KEY"]
        except KeyError:
            self.SECRET_KEY = ""

    @staticmethod
    def check(app: Flask):
        if not app.config["SECRET_KEY"]:
            raise RuntimeError("'SECRET_KEY' conf variable is undefined")
