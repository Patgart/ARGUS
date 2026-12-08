# SPDX-License-Identifier: AGPL-3.0-only
"""Finding persistence against PostgreSQL as the runtime role (ADR 0004)."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from sqlalchemy import Connection, Engine, create_engine, text
from sqlalchemy.exc import ProgrammingError

from argus.config import DatabaseSettings
from argus.domain.audit import Actor
from argus.domain.findings import Detection, change_status, record_absence, record_detection
from argus.domain.lifecycle import ActorKind, Confidence, Status
from tests.postgres import Cluster, alembic

T0 = datetime(2026, 12, 1, tzinfo=UTC)


@pytest.fixture
def engine(cluster: Cluster, monkeypatch: pytest.MonkeyPatch) -> Iterator[Engine]:
    alembic(cluster, monkeypatch, upgrade="head")
    for key, value in cluster.env("argus").items():
        monkeypatch.setenv(key, value)
    engine = create_engine(DatabaseSettings().url)  # type: ignore[call-arg]
    yield engine
    engine.dispose()


def insert(connection: Connection, sql: str, **params: object) -> UUID:
    value: UUID = connection.execute(text(sql + " RETURNING id"), params).scalar_one()
    return value


def run(connection: Connection, source: UUID, status: str, completeness: str, at: datetime) -> UUID:
    return insert(
        connection,
        "INSERT INTO collection_run (source_instance_id, started_at, finished_at, status,"
        " completeness) VALUES (:s, :at, :at, :status, :c)",
        s=source,
        at=at,
        status=status,
        c=completeness,
    )


def status_of(connection: Connection, finding: UUID) -> str:
    value: str = connection.execute(
        text("SELECT status FROM finding WHERE id = :id"), {"id": finding}
    ).scalar_one()
    return value


def test_lifecycle_against_postgres(engine: Engine) -> None:
    with engine.begin() as c:
        scanner = insert(c, "INSERT INTO source_instance (kind, name) VALUES ('scanner', 's1')")
        edr = insert(c, "INSERT INTO source_instance (kind, name) VALUES ('edr', 'e1')")
        asset = insert(c, "INSERT INTO asset (display_name) VALUES ('web01')")
        cve = insert(
            c, "INSERT INTO vulnerability (scheme, identifier) VALUES ('CVE', 'CVE-2026-0001')"
        )
        detection = Detection(asset, cve, Confidence.SUSPECTED, T0, "pkg:deb/debian/openssl")

        # Two sources report the same vulnerability: one finding, two evidence records.
        first = record_detection(c, run(c, scanner, "succeeded", "complete", T0), detection)
        second_run = run(c, edr, "succeeded", "complete", T0 + timedelta(hours=1))
        second = record_detection(
            c,
            second_run,
            Detection(
                asset, cve, Confidence.CONFIRMED, T0 + timedelta(hours=1), detection.component_key
            ),
        )
        assert first.state.status is Status.OPEN and second.state.confidence is Confidence.CONFIRMED
        finding = c.execute(text("SELECT id FROM finding")).scalar_one()
        assert c.execute(text("SELECT count(*) FROM finding_evidence")).scalar_one() == 2

        # Failed and partial runs do not resolve the finding.
        for status, completeness in (("failed", "unknown"), ("succeeded", "partial")):
            failed = run(c, scanner, status, completeness, T0 + timedelta(hours=2))
            transition = record_absence(
                c,
                failed,
                finding,
                T0 + timedelta(hours=2),
                covers_asset=True,
                detects_vulnerability=True,
            )
            assert not transition.changed
            assert status_of(c, finding) == "open"

        # A complete run that covers the asset resolves it; reappearance reopens it.
        complete = run(c, scanner, "succeeded", "complete", T0 + timedelta(hours=3))
        record_absence(
            c,
            complete,
            finding,
            T0 + timedelta(hours=3),
            covers_asset=True,
            detects_vulnerability=True,
        )
        assert status_of(c, finding) == "resolved"
        record_detection(
            c,
            run(c, edr, "succeeded", "partial", T0 + timedelta(hours=4)),
            Detection(
                asset, cve, Confidence.CONFIRMED, T0 + timedelta(hours=4), detection.component_key
            ),
        )
        assert status_of(c, finding) == "open"

        events = c.execute(
            text("SELECT from_status, to_status FROM finding_event ORDER BY seq")
        ).all()
        assert [tuple(e) for e in events] == [
            (None, "open"),
            ("open", "resolved"),
            ("resolved", "open"),
        ]
        kinds = c.execute(
            text("SELECT kind, count(*) FROM finding_evidence GROUP BY kind ORDER BY kind")
        ).all()
        assert [tuple(k) for k in kinds] == [("absent", 1), ("inconclusive", 2), ("present", 3)]


def test_delayed_evidence_preserves_the_newer_workflow_state(engine: Engine) -> None:
    with engine.begin() as c:
        source = insert(c, "INSERT INTO source_instance (kind, name) VALUES ('fixture', 'source')")
        asset = insert(c, "INSERT INTO asset (display_name) VALUES ('fixture-host')")
        vulnerability = insert(
            c, "INSERT INTO vulnerability (scheme, identifier) VALUES ('TEST', 'delayed')"
        )

        def detect(at: datetime) -> None:
            record_detection(
                c,
                run(c, source, "succeeded", "complete", at),
                Detection(asset, vulnerability, Confidence.CONFIRMED, at),
            )

        detect(T0 + timedelta(hours=2))
        finding = c.execute(text("SELECT id FROM finding")).scalar_one()

        def absent(at: datetime) -> None:
            record_absence(
                c,
                run(c, source, "succeeded", "complete", at),
                finding,
                at,
                covers_asset=True,
                detects_vulnerability=True,
            )

        absent(T0 + timedelta(hours=1))
        absent(T0 + timedelta(hours=2))
        assert status_of(c, finding) == "open"

        absent(T0 + timedelta(hours=3))
        absent(T0 + timedelta(hours=5))
        detect(T0)
        detect(T0 + timedelta(hours=4))
        assert status_of(c, finding) == "resolved"
        timestamps = c.execute(text("SELECT first_seen, last_seen FROM finding")).one()
        assert tuple(timestamps) == (T0, T0 + timedelta(hours=4))
        assert c.execute(text("SELECT count(*) FROM finding_evidence")).scalar_one() == 7
        assert c.execute(text("SELECT count(*) FROM finding_event")).scalar_one() == 2

        detect(T0 + timedelta(hours=6))
        assert status_of(c, finding) == "open"


def fresh_run(connection: Connection, source: UUID) -> UUID:
    """A run the database starts now, after any decision made earlier in the transaction."""
    return insert(
        connection,
        "INSERT INTO collection_run (source_instance_id, started_at, finished_at, status,"
        " completeness) VALUES (:s, clock_timestamp(), clock_timestamp(), 'succeeded',"
        " 'complete')",
        s=source,
    )


def test_verification_orders_evidence_on_the_server_clock(engine: Engine) -> None:
    """Skewed source clocks: only runs started after a request verify it (REV-DATABASE-005)."""
    reviewer = Actor(ActorKind.USER, "fixture-reviewer")
    with engine.begin() as c:
        source = insert(c, "INSERT INTO source_instance (kind, name) VALUES ('fixture', 'skew')")
        asset = insert(c, "INSERT INTO asset (display_name) VALUES ('skew-host')")
        vulnerability = insert(
            c, "INSERT INTO vulnerability (scheme, identifier) VALUES ('TEST', 'skew')"
        )
        record_detection(
            c,
            run(c, source, "succeeded", "complete", T0),
            Detection(asset, vulnerability, Confidence.CONFIRMED, T0),
        )
        finding = c.execute(text("SELECT id FROM finding")).scalar_one()

        def request() -> None:
            change_status(c, finding, Status.PENDING_VERIFICATION, reviewer, "patched")
            assert status_of(c, finding) == "pending_verification"

        def absent(run_id: UUID, at: datetime) -> None:
            record_absence(c, run_id, finding, at, covers_asset=True, detects_vulnerability=True)

        ahead = datetime.now(UTC) + timedelta(minutes=1)
        request()
        # A run that started before the request cannot verify it, even if the source clock
        # runs ahead of the database.
        absent(
            run(c, source, "succeeded", "complete", T0 + timedelta(hours=1)),
            ahead,
        )
        assert status_of(c, finding) == "pending_verification"

        # A run started after the request verifies it, even if the source clock lags.
        absent(fresh_run(c, source), T0 + timedelta(hours=1))
        assert status_of(c, finding) == "resolved"

        # Reopen, request again, and let a lagging source report the finding: it reopens.
        record_detection(
            c,
            fresh_run(c, source),
            Detection(asset, vulnerability, Confidence.CONFIRMED, ahead + timedelta(seconds=1)),
        )
        assert status_of(c, finding) == "open"
        request()
        record_detection(
            c,
            run(c, source, "succeeded", "complete", T0 + timedelta(hours=2)),
            Detection(asset, vulnerability, Confidence.CONFIRMED, ahead + timedelta(seconds=2)),
        )
        assert status_of(c, finding) == "pending_verification"
        record_detection(
            c,
            fresh_run(c, source),
            Detection(asset, vulnerability, Confidence.CONFIRMED, T0 + timedelta(hours=3)),
        )
        assert status_of(c, finding) == "open"


def test_evidence_is_append_only_for_the_runtime_role(engine: Engine) -> None:
    with engine.connect() as c:
        for statement in (
            "UPDATE finding_evidence SET kind = 'absent'",
            "DELETE FROM finding_evidence",
            "DELETE FROM finding",
            "UPDATE finding_event SET reason = 'x'",
        ):
            with pytest.raises(ProgrammingError, match="permission denied"):
                c.execute(text(statement))
            c.rollback()


def test_database_rejects_inconsistent_runs_and_duplicate_strong_identifiers(
    engine: Engine,
) -> None:
    with engine.connect() as c:
        source = insert(c, "INSERT INTO source_instance (kind, name) VALUES ('netbox', 'n1')")
        with pytest.raises(Exception, match="ck_run_complete_success"):
            run(c, source, "failed", "complete", T0)
        c.rollback()
        source = insert(c, "INSERT INTO source_instance (kind, name) VALUES ('netbox', 'n2')")
        a = insert(c, "INSERT INTO asset (display_name) VALUES ('a')")
        b = insert(c, "INSERT INTO asset (display_name) VALUES ('b')")
        sql = (
            "INSERT INTO asset_identifier (asset_id, kind, namespace, value, strong,"
            " source_instance_id) VALUES (:a, :kind, :ns, :v, :strong, :s)"
        )
        for asset in (a, b):  # weak identifiers may repeat across assets
            insert(c, sql, a=asset, kind="ip", ns="vrf-a", v="10.0.0.5", strong=False, s=source)
        insert(c, sql, a=a, kind="serial_number", ns="fortinet", v="X1", strong=True, s=source)
        with pytest.raises(Exception, match="uq_identifier_strong"):
            insert(c, sql, a=b, kind="serial_number", ns="fortinet", v="X1", strong=True, s=source)
        c.rollback()
        with pytest.raises(Exception, match="ck_identifier_strength"):
            insert(c, sql, a=a, kind="ip", ns="vrf-a", v="10.0.0.9", strong=True, s=source)
