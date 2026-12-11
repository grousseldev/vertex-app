import dotenv
from flask import Flask
from werkzeug.exceptions import HTTPException

from app import (
    auth,
    health,
    me,
    models,  # noqa: F401
    traces,
)
from app.config import Config
from app.extensions import db, migrate, redis, strava


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    dotenv.load_dotenv()
    app.config.from_object(Config())
    if test_config is not None:
        app.config.from_mapping(test_config)
    Config.check(app)
    db.init_app(app)
    migrate.init_app(app, db)
    redis.init_app(app)
    strava.init_app(app)

    # API blueprints
    app.register_blueprint(health.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(me.bp)
    app.register_blueprint(traces.bp)

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return {"error": error.name, "message": error.description}, error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception(error)
        return {
            "error": "Internal server error",
            "message": "An error has occurred.",
        }, 500

    return app
