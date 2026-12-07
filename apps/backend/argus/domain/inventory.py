# SPDX-License-Identifier: AGPL-3.0-only
"""Transactional inventory ingestion for the ARGUS-004 synthetic fixtures."""

import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from typing import Any
from uuid import UUID

from sqlalchemy import Connection, text

from argus.domain.identity import Identifier, IdentifierKind, correlate, normalise
from argus.domain.provenance import validate_observed_at


@dataclass(frozen=True)
class InventoryRecord:
    source_record_id: str
    display_name: str
    observed_at: datetime
    identifiers: tuple[Identifier, ...]
    data: dict[str, Any]


@dataclass(frozen=True)
class IngestedObservation:
    asset_id: UUID
    observation_id: UUID


class IdentityConflict(ValueError):
    def __init__(self, asset_ids: tuple[UUID, ...]) -> None:
        super().__init__("Strong identifiers match multiple assets")
        self.asset_ids = asset_ids


def start_collection_run(connection: Connection, source_id: UUID) -> UUID:
    """Create a running collection. The database supplies its start time."""
    run_id: UUID = connection.execute(
        text(
            "INSERT INTO collection_run (source_instance_id, started_at) "
            "VALUES (:source, clock_timestamp()) RETURNING id"
        ),
        {"source": source_id},
    ).scalar_one()
    return run_id


def ingest_observation(
    connection: Connection, source_id: UUID, run_id: UUID, record: InventoryRecord
) -> IngestedObservation:
    """Correlate and persist one record inside the caller's PostgreSQL transaction."""
    run = connection.execute(
        text("SELECT source_instance_id, status FROM collection_run WHERE id = :id FOR UPDATE"),
        {"id": run_id},
    ).one_or_none()
    if run is None or run.source_instance_id != source_id:
        raise ValueError("Collection run does not belong to the source instance")
    validate_observed_at(connection, record.observed_at)
    if any(item.kind is IdentifierKind.SOURCE_RECORD for item in record.identifiers):
        raise ValueError("Source record identifiers are derived from the collection")
    source_record = normalise(IdentifierKind.SOURCE_RECORD, record.source_record_id, str(source_id))
    identifiers = {normalise(item.kind, item.value, item.namespace) for item in record.identifiers}
    identifiers.add(source_record)
    name = record.display_name.strip()
    if not name:
        raise ValueError("Asset display name is empty")
    keys = sorted(
        (item.kind.value, item.namespace, item.value, item.strong) for item in identifiers
    )
    encoded_keys = [
        {"kind": kind, "namespace": namespace, "value": value, "strong": strong}
        for kind, namespace, value, strong in keys
    ]
    payload = json.dumps(
        {
            "schema_version": 1,
            "display_name": name,
            "identifiers": encoded_keys,
            "data": record.data,
        },
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    )
    params = {
        "run": run_id,
        "record": source_record.value,
        "payload": payload,
        "hash": sha256(payload.encode()).hexdigest(),
        "at": record.observed_at,
    }
    replay = connection.execute(
        text(
            "SELECT id, asset_id FROM observation WHERE collection_run_id = :run "
            "AND source_record_id = :record AND payload_sha256 = :hash"
        ),
        params,
    ).one_or_none()
    if replay is not None:
        if replay.asset_id is None:
            raise ValueError("Existing observation has no correlated asset")
        return IngestedObservation(replay.asset_id, replay.id)
    if run.status != "running":
        raise ValueError("New observations require a running collection")

    asset_id = _correlate_asset(connection, identifiers, name)
    connection.execute(
        text(
            """
            INSERT INTO asset_identifier
                (asset_id, kind, namespace, value, strong, source_instance_id,
                 first_seen, last_seen)
            SELECT :asset, kind, namespace, value, strong, :source, :at, :at
            FROM jsonb_to_recordset(CAST(:keys AS jsonb))
                AS key(kind text, namespace text, value text, strong boolean)
            ORDER BY kind, namespace, value
            ON CONFLICT ON CONSTRAINT uq_identifier_per_asset DO UPDATE SET
                first_seen = LEAST(asset_identifier.first_seen, EXCLUDED.first_seen),
                last_seen = GREATEST(asset_identifier.last_seen, EXCLUDED.last_seen)
            """
        ),
        {
            "asset": asset_id,
            "source": source_id,
            "at": record.observed_at,
            "keys": json.dumps(encoded_keys),
        },
    )
    observation_id: UUID = connection.execute(
        text(
            """
            INSERT INTO observation
                (collection_run_id, asset_id, source_record_id, observed_at,
                 payload, payload_sha256)
            VALUES (:run, :asset, :record, :at, CAST(:payload AS jsonb), :hash)
            RETURNING id
            """
        ),
        {**params, "asset": asset_id},
    ).scalar_one()
    return IngestedObservation(asset_id, observation_id)


def _correlate_asset(
    connection: Connection, identifiers: set[Identifier], display_name: str
) -> UUID:
    strong_keys = [
        [item.kind.value, item.namespace, item.value] for item in identifiers if item.strong
    ]
    # Lock exact identity keys across sources before looking for existing assets. Use a
    # deterministic order even if distinct keys happen to hash to the same lock.
    lock_keys = {
        int.from_bytes(sha256(json.dumps(key).encode()).digest()[:8], signed=True)
        for key in strong_keys
    }
    for key in sorted(lock_keys):
        connection.execute(text("SELECT pg_advisory_xact_lock(CAST(:key AS bigint))"), {"key": key})
    owned: dict[UUID, list[Identifier]] = defaultdict(list)
    rows = connection.execute(
        text(
            """
            SELECT id.asset_id, id.kind, id.namespace, id.value
            FROM jsonb_array_elements(CAST(:keys AS jsonb)) AS k(key)
            JOIN asset_identifier AS id
              ON id.kind = key->>0 AND id.namespace = key->>1 AND id.value = key->>2
            WHERE id.strong
            """
        ),
        {"keys": json.dumps(strong_keys)},
    )
    for row in rows:
        owned[row.asset_id].append(Identifier(IdentifierKind(row.kind), row.value, row.namespace))
    match = correlate(owned, identifiers)
    if match.conflict:
        raise IdentityConflict(match.conflict)
    if match.asset_id is not None:
        return match.asset_id
    asset_id: UUID = connection.execute(
        text("INSERT INTO asset (display_name) VALUES (:name) RETURNING id"), {"name": display_name}
    ).scalar_one()
    return asset_id
