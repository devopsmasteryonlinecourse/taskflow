"""TaskFlow: a small task-tracking web application.

create_app() is the application factory. Gunicorn (wsgi.py), the Flask
development server and the test suite all build the app through it.
"""

import logging
import os
import time
from pathlib import Path

from flask import Flask, g, request

from . import db
from .logs import configure_logging
from .routes import api, web


def create_app(test_config=None):
    """Build and configure a TaskFlow application instance."""
    app = Flask(__name__)

    # Settings come from environment variables; tests pass overrides directly.
    default_db = Path(app.instance_path) / "taskflow.db"
    app.config.from_mapping(
        DATABASE_URL=os.environ.get("DATABASE_URL") or f"sqlite:///{default_db}",
        APP_VERSION=os.environ.get("APP_VERSION", "dev"),
        TASKFLOW_ENV=os.environ.get("TASKFLOW_ENV", "development"),
        LOG_LEVEL=os.environ.get("LOG_LEVEL", "INFO"),
        DB_CONNECT_ATTEMPTS=5,
    )
    if test_config:
        app.config.update(test_config)

    configure_logging(app)
    db.init_app(app)
    app.register_blueprint(web)
    app.register_blueprint(api)
    _log_requests(app)

    app.logger.info(
        "TaskFlow started (env=%s, database=%s)",
        app.config["TASKFLOW_ENV"],
        db.backend(app.config["DATABASE_URL"]),
    )
    return app


def _log_requests(app):
    """Write one JSON log line per request with its status and duration."""

    @app.before_request
    def start_timer():
        g.start_time = time.perf_counter()

    @app.after_request
    def log_request(response):
        duration_ms = (time.perf_counter() - g.get("start_time", time.perf_counter())) * 1000
        status = response.status_code
        if status >= 500:
            level = logging.ERROR
        elif status >= 400:
            level = logging.WARNING
        else:
            level = logging.INFO
        app.logger.log(
            level,
            "%s %s %s",
            request.method,
            request.path,
            status,
            extra={
                "method": request.method,
                "path": request.path,
                "status": status,
                "duration_ms": round(duration_ms, 2),
            },
        )
        return response

