"""JSON logging: every log line is one JSON object written to stdout.

Containers and Kubernetes collect stdout, and a log pipeline (such as
Logstash) can parse each line without custom patterns. Request log lines
carry these fields:

    time, level, message, method, path, status, duration_ms, version
"""

import json
import logging
import sys
from datetime import datetime, timezone

REQUEST_FIELDS = ("method", "path", "status", "duration_ms")


class JsonFormatter(logging.Formatter):
    """Format a log record as a single line of JSON."""

    def __init__(self, version):
        super().__init__()
        self.version = version

    def format(self, record):
        entry = {
            "time": datetime.fromtimestamp(record.created, tz=timezone.utc)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z"),
            "level": record.levelname,
            "message": record.getMessage(),
        }
        for field in REQUEST_FIELDS:
            if hasattr(record, field):
                entry[field] = getattr(record, field)
        entry["version"] = self.version
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry)


def configure_logging(app):
    """Send the app logger's output to stdout as JSON."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter(app.config["APP_VERSION"]))
    app.logger.handlers[:] = [handler]
    app.logger.setLevel(app.config["LOG_LEVEL"].upper())
    app.logger.propagate = False
