# SPDX-License-Identifier: AGPL-3.0-only
import json
import logging
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from argus.api import create_app
from argus.config import APISettings
from argus.logs import JsonFormatter

DEV_TOKEN = "synthetic-dev-token-for-logging-tests"  # noqa: S105


def test_formatter_emits_one_json_object_with_fields() -> None:
    record = logging.LogRecord("argus.test", logging.WARNING, __file__, 1, "event_name", None, None)
    record.fields = {"request_id": "abc", "level": "overwrite attempt"}
    document = json.loads(JsonFormatter().format(record))
    assert document["message"] == "event_name"
    assert document["level"] == "WARNING"
    assert document["request_id"] == "abc"
    assert document["ts"].endswith("+00:00")


def request_logs(caplog: pytest.LogCaptureFixture) -> list[dict[str, object]]:
    return [
        record.fields  # type: ignore[attr-defined]
        for record in caplog.records
        if record.getMessage() == "http_request"
    ]


def test_request_log_has_route_template_principal_and_no_secrets(
    caplog: pytest.LogCaptureFixture,
) -> None:
    services = Mock()
    services.readiness.return_value = {"database": "ok"}
    services.scheduler.return_value = True
    settings = APISettings(environment="development", dev_auth_enabled=True, dev_token=DEV_TOKEN)
    caplog.set_level(logging.INFO)
    with TestClient(create_app(settings, services)) as client:
        client.get("/api/v1/system/status", headers={"Authorization": f"Bearer {DEV_TOKEN}"})
        client.get("/api/v1/system/status", headers={"Authorization": "Bearer wrong"})
    authorised, rejected = request_logs(caplog)
    assert authorised["route"] == "/api/v1/system/status"
    assert authorised["principal"] == "local-developer"
    assert authorised["status"] == 200
    assert rejected["principal"] is None and rejected["status"] == 401
    assert any(r.getMessage() == "authentication_failed" for r in caplog.records)
    assert DEV_TOKEN not in caplog.text
    assert "wrong" not in caplog.text


def test_uvicorn_access_log_is_suppressed() -> None:
    from argus.logs import configure_logging

    configure_logging()
    access = logging.getLogger("uvicorn.access")
    assert access.handlers == [] and access.propagate is False
    assert logging.getLogger("uvicorn.error").propagate is True
