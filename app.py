import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, current_app, request
from flask_wtf import FlaskForm, CSRFProtect
from flask_bootstrap import Bootstrap5

from extensions import db
import models


PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")


class Application(Flask):
    def log_exception(self, exc_info):
        exception = exc_info[1]
        self.logger.error(
            "Unhandled exception while handling %s %s (%s)",
            request.method,
            request.endpoint or "unmatched route",
            type(exception).__name__,
        )


def _configure_logging(app):
    level_name = app.config["LOG_LEVEL"].upper()
    level = logging.getLevelName(level_name)
    if not isinstance(level, int):
        raise ValueError(f"Invalid LOG_LEVEL: {level_name}")

    app.logger.setLevel(level)
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s [%(name)s] %(message)s"
    )
    for handler in app.logger.handlers:
        handler.setFormatter(formatter)


def create_app(test_config=None):
    app = Application(__name__, instance_relative_config=True)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    default_database = f"sqlite:///{Path(app.instance_path) / 'livros.db'}"
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-only-change-me"),
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", default_database),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        LOG_LEVEL=os.getenv("LOG_LEVEL", "INFO"),
    )
    if test_config:
        app.config.update(test_config)

    _configure_logging(app)
    app.logger.info("Initializing application")

    bootstrap = Bootstrap5(app)
    #csrf = CSRFProtect(app)

    db.init_app(app)

    from routes import main

    app.register_blueprint(main)
    with app.app_context():
        models.db.create_all()
    app.logger.info("Application initialized; database schema is ready")

    @app.cli.command("init-db")
    def init_db():
        """Create the database tables."""
        db.create_all()
        current_app.logger.info("Database tables initialized")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true",
    )
