# SPDX-License-Identifier: AGPL-3.0-only
"""Verify the synthetic ingestion boundary under the runtime PostgreSQL role."""

from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta
from threading import Barrier
from uuid import UUID

import pytest
from sqlalchemy import Connection, Engine, create_engine, text

from argus.config import DatabaseSettings
from argus.domain.findings import Detection, record_absence, record_detection
from argus.domain.identity import Identifier, IdentifierKind
from argus.domain.inventory import (
    IdentityConflict,
    IngestedObservation,
    InventoryRecord,
    ingest_observation,
    start_collection_run,
)
from argus.domain.lifecycle import Confidence
from tests.postgres import Cluster, alembic


@pytest.fixture
def inventory_engine(cluster: Cluster, monkeypatch: pytest.MonkeyPatch) -> Iterator[Engine]:
    alembic(cluster, monkeypatch, upgrade="head")
    for key, value in cluster.env("argus").items():
        monkeypatch.setenv(key, value)
    engine = create_engine(DatabaseSettings().url)  # type: ignore[call-arg]
    try:
        yield engine
    finally:
        engine.dispose()


def source_run(connection: Connection, name: str) -> tuple[UUID, UUID]:
    source: UUID = connection.execute(
        text("INSERT INTO source_instance (kind, name) VALUES ('fixture', :name) RETURNING id"),
        {"name": name},
    ).scalar_one()
    return source, start_collection_run(connection, source)


def sample(connection: Connection, *identifiers: Identifier) -> InventoryRecord:
    now: datetime = connection.execute(text("SELECT clock_timestamp()")).scalar_one()
    return InventoryRecord("device-1", "fixture host", now, identifiers, {"vendor": "example"})


def test_replay_and_database_generated_run_start(inventory_engine: Engine) -> None:
    with inventory_engine.begin() as c:
        before = c.execute(text("SELECT clock_timestamp()")).scalar_one()
        source, run = source_run(c, "fixture")
        started = c.execute(text("SELECT started_at FROM collection_run")).scalar_one()
        after = c.execute(text("SELECT clock_timestamp()")).scalar_one()
        assert before <= started <= after

        record = sample(
            c,
            Identifier(IdentifierKind.IP, "192.0.2.1", "office"),
            Identifier(IdentifierKind.HOSTNAME, "Example"),
        )
        observed = ingest_observation(c, source, run, record)
        c.execute(
            text(
                "UPDATE collection_run SET status = 'succeeded', completeness = 'complete', "
                "finished_at = clock_timestamp()"
            )
        )
        repeated = replace(
            record,
            identifiers=tuple(reversed(record.identifiers)),
            observed_at=record.observed_at + timedelta(seconds=1),
        )
        assert ingest_observation(c, source, run, repeated) == observed
        row = c.execute(text("SELECT payload, observed_at FROM observation")).one()
        assert row.payload["schema_version"] == 1
        assert row.observed_at == record.observed_at
        assert c.execute(text("SELECT count(*) FROM asset_identifier")).scalar_one() == 3
        with pytest.raises(ValueError, match="running collection"):
            ingest_observation(c, source, run, replace(record, data={"vendor": "changed"}))


def test_weak_matches_and_conflicting_strong_keys(inventory_engine: Engine) -> None:
    with inventory_engine.begin() as c:
        first_source, first_run = source_run(c, "first")
        second_source, second_run = source_run(c, "second")
        weak = Identifier(IdentifierKind.IP, "192.0.2.1", "office")
        serial = Identifier(IdentifierKind.SERIAL_NUMBER, " a-20 ", " Example ")
        hardware = Identifier(IdentifierKind.HARDWARE_UUID, "b85eb1ab-c4c6-4371-b5f1-eea48c56b0aa")
        first = ingest_observation(c, first_source, first_run, sample(c, weak, serial))
        second = ingest_observation(c, second_source, second_run, sample(c, weak, hardware))
        assert first.asset_id != second.asset_id

        with pytest.raises(IdentityConflict) as error:
            ingest_observation(c, first_source, first_run, sample(c, serial, hardware))
        assert set(error.value.asset_ids) == {first.asset_id, second.asset_id}
        assert c.execute(text("SELECT count(*) FROM observation")).scalar_one() == 2
        assert c.execute(text("SELECT count(*) FROM asset_identifier")).scalar_one() == 6


def test_evidence_validates_timestamp_and_provenance(inventory_engine: Engine) -> None:
    with inventory_engine.begin() as c:
        source, run = source_run(c, "correct")
        other_source, other_run = source_run(c, "different")
        record = sample(c)
        with pytest.raises(ValueError, match="source instance"):
            ingest_observation(c, other_source, run, record)
        with pytest.raises(ValueError, match="derived"):
            injected = Identifier(IdentifierKind.SOURCE_RECORD, "device-x", str(other_source))
            ingest_observation(c, source, run, replace(record, identifiers=(injected,)))
        future = record.observed_at + timedelta(hours=1)
        with pytest.raises(ValueError, match="future clock skew"):
            ingest_observation(c, source, run, replace(record, observed_at=future))
        with pytest.raises(ValueError, match="time zone"):
            ingest_observation(
                c, source, run, replace(record, observed_at=future.replace(tzinfo=None))
            )
        assert c.execute(text("SELECT count(*) FROM asset")).scalar_one() == 0

        valid = ingest_observation(c, source, run, record)
        other = ingest_observation(c, other_source, other_run, record)
        vulnerability = c.execute(
            text("INSERT INTO vulnerability (scheme, identifier) VALUES ('TEST', '1') RETURNING id")
        ).scalar_one()
        detection = Detection(
            valid.asset_id,
            vulnerability,
            Confidence.CONFIRMED,
            record.observed_at,
            observation_id=valid.observation_id,
        )
        with pytest.raises(ValueError, match="collection run"):
            record_detection(c, other_run, detection)
        with pytest.raises(ValueError, match="finding asset"):
            record_detection(c, run, replace(detection, asset_id=other.asset_id))
        with pytest.raises(ValueError, match="future clock skew"):
            record_detection(c, run, replace(detection, observed_at=future, observation_id=None))
        record_detection(c, run, detection)
        finding = c.execute(text("SELECT id FROM finding")).scalar_one()
        with pytest.raises(ValueError, match="future clock skew"):
            record_absence(c, run, finding, future, covers_asset=True, detects_vulnerability=True)
        assert c.execute(text("SELECT count(*) FROM finding_evidence")).scalar_one() == 1


def test_rollback_removes_whole_ingestion(inventory_engine: Engine) -> None:
    with inventory_engine.begin() as c:
        source, run = source_run(c, "rollback")
    with inventory_engine.connect() as c:
        ingest_observation(c, source, run, sample(c))
        c.rollback()
        for table in ("asset", "asset_identifier", "observation"):
            assert c.execute(text(f"SELECT count(*) FROM {table}")).scalar_one() == 0  # noqa: S608


def test_concurrent_sources_share_one_strong_identity(inventory_engine: Engine) -> None:
    with inventory_engine.begin() as c:
        sources = [source_run(c, name) for name in ("left", "right")]
        record = sample(c, Identifier(IdentifierKind.SERIAL_NUMBER, "fixture-serial", "vendor"))
    barrier = Barrier(2, timeout=5)

    def ingest(binding: tuple[UUID, UUID]) -> IngestedObservation:
        with inventory_engine.begin() as c:
            barrier.wait()
            return ingest_observation(c, *binding, record)

    with ThreadPoolExecutor(max_workers=2) as pool:
        first, second = pool.map(ingest, sources)
    assert first.asset_id == second.asset_id
    assert first.observation_id != second.observation_id
