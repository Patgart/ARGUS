# SPDX-License-Identifier: AGPL-3.0-only
"""Manual finding changes and the audit trail against PostgreSQL (runtime role)."""

from collections.abc import Iterator
from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import ProgrammingError

from argus.config import DatabaseSettings
from argus.domain.audit import Actor
from argus.domain.findings import Detection, change_status, record_detection
from argus.domain.lifecycle import ActorKind, Confidence, Status, TransitionError
from tests.postgres import Cluster, alembic

ANALYST = Actor(ActorKind.USER, "analyst@example.test")


@pytest.fixture
def engine(cluster: Cluster, monkeypatch: pytest.MonkeyPatch) -> Iterator[Engine]:
    alembic(cluster, monkeypatch, upgrade="head")
    for key, value in cluster.env("argus").items():
        monkeypatch.setenv(key, value)
    engine = create_engine(DatabaseSettings().url)  # type: ignore[call-arg]
    yield engine
    engine.dispose()


def open_finding(engine: Engine) -> UUID:
    with engine.begin() as c:
        source = c.execute(
            text("INSERT INTO source_instance (kind, name) VALUES ('fixture', 'f') RETURNING id")
        ).scalar_one()
        run = c.execute(
            text(
                "INSERT INTO collection_run (source_instance_id, finished_at, status, completeness)"
                " VALUES (:s, now(), 'succeeded', 'complete') RETURNING id"
            ),
            {"s": source},
        ).scalar_one()
        asset = c.execute(
            text("INSERT INTO asset (display_name) VALUES ('fw01') RETURNING id")
        ).scalar_one()
        vulnerability = c.execute(
            text(
                "INSERT INTO vulnerability (scheme, identifier) VALUES ('CVE', 'CVE-2026-0002')"
                " RETURNING id"
            )
        ).scalar_one()
        record_detection(
            c, run, Detection(asset, vulnerability, Confidence.CONFIRMED, datetime.now(UTC))
        )
        finding: UUID = c.execute(text("SELECT id FROM finding")).scalar_one()
    return finding


def test_manual_change_and_audit_commit_together(engine: Engine) -> None:
    finding = open_finding(engine)
    request = uuid4()
    with engine.begin() as c:
        change_status(
            c, finding, Status.RISK_ACCEPTED, ANALYST, "Compensating control CC-7", request
        )
    with engine.connect() as c:
        assert c.execute(text("SELECT status FROM finding")).scalar_one() == "risk_accepted"
        audit = c.execute(
            text("SELECT actor_id, action, outcome, request_id, detail FROM audit_event")
        ).one()
        assert audit.actor_id == ANALYST.id
        assert audit.outcome == "success" and audit.request_id == request
        assert audit.detail["to"] == "risk_accepted"
        event = c.execute(
            text("SELECT actor_kind, to_status FROM finding_event ORDER BY seq DESC LIMIT 1")
        ).one()
        assert tuple(event) == ("user", "risk_accepted")


def test_rolled_back_change_leaves_no_audit_record(engine: Engine) -> None:
    finding = open_finding(engine)
    with engine.connect() as c:
        change_status(c, finding, Status.MITIGATED, ANALYST, "WAF rule")
        c.rollback()
        assert c.execute(text("SELECT count(*) FROM audit_event")).scalar_one() == 0
        assert c.execute(text("SELECT status FROM finding")).scalar_one() == "open"


def test_denied_changes_are_audited(engine: Engine) -> None:
    finding = open_finding(engine)
    with engine.begin() as c:
        with pytest.raises(TransitionError):
            change_status(c, finding, Status.FALSE_POSITIVE, Actor(ActorKind.AI, "cortex"), "x")
        with pytest.raises(TransitionError):
            change_status(c, finding, Status.RESOLVED, ANALYST, "patched")
    with engine.connect() as c:
        rows = c.execute(text("SELECT actor_kind, outcome FROM audit_event ORDER BY seq")).all()
        assert [tuple(r) for r in rows] == [("ai", "denied"), ("user", "denied")]
        assert c.execute(text("SELECT status FROM finding")).scalar_one() == "open"


def test_audit_trail_is_append_only(engine: Engine) -> None:
    with engine.connect() as c:
        for statement in ("UPDATE audit_event SET outcome = 'success'", "DELETE FROM audit_event"):
            with pytest.raises(ProgrammingError, match="permission denied"):
                c.execute(text(statement))
            c.rollback()
