import dotenv
from flask import Flask
from werkzeug.exceptions import HTTPException

from app import health
from app.config import Config


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    dotenv.load_dotenv()
    app.config.from_object(Config())
    if test_config is not None:
        app.config.from_mapping(test_config)
    Config.check(app)
    app.register_blueprint(health.bp)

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
