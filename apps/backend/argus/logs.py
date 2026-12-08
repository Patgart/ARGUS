# SPDX-License-Identifier: AGPL-3.0-only
"""JSON logging for the API and background workers.

Every record is one JSON object with a UTC timestamp, level, logger and message. Structured
fields are passed with ``extra={"fields": {...}}``. Values are never interpolated into the
message, so log processors can index them and secrets are not hidden in free text.
"""

import json
import logging
from datetime import UTC, datetime
from typing import Any

FIELDS = "fields"
_HANDLER_NAME = "argus-json"


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        document: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        fields = getattr(record, FIELDS, None)
        if isinstance(fields, dict):
            document.update({key: value for key, value in fields.items() if key not in document})
        if record.exc_info and record.exc_info[0] is not None:
            document["exception"] = record.exc_info[0].__name__
        return json.dumps(document, default=str, separators=(",", ":"))


def configure_logging(level: str = "INFO") -> None:
    """Route the root, Uvicorn and Celery loggers through one JSON handler on stderr."""
    handler = logging.StreamHandler()
    handler.set_name(_HANDLER_NAME)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [h for h in root.handlers if h.get_name() != _HANDLER_NAME] + [handler]
    root.setLevel(level)
    for name in ("uvicorn", "uvicorn.error", "celery"):
        logger = logging.getLogger(name)
        logger.handlers = []
        logger.propagate = True
    # The API middleware writes access records with route templates; Uvicorn's access log would
    # add raw paths, query strings and client addresses.
    access = logging.getLogger("uvicorn.access")
    access.handlers = []
    access.propagate = False
