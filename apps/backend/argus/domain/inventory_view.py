# SPDX-License-Identifier: AGPL-3.0-only
"""Current inventory read model with provenance (ARGUS-005, REV-DATABASE-007).

Observations stay append-only history. The current state of a source record is its
observation that wins this precedence, in order:

1. the latest ``observed_at`` (source time, bounded by the five-minute future guard);
2. the latest ``recorded_at`` (database time of the ingesting transaction);
3. the greatest observation ``id``.

The third rule only separates observations that share both times, which happens when one
transaction stores two payloads with the same source time. It is arbitrary but stable, so
every reader and every page agrees on the winner. Each source record of an asset is shown
separately: two records from one source can legitimately describe the same asset.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import Connection, text

MAX_PAGE = 200


@dataclass(frozen=True)
class IdentifierView:
    kind: str
    namespace: str
    value: str
    strong: bool


@dataclass(frozen=True)
class SourceRecordView:
    source_instance_id: UUID
    source_name: str
    source_kind: str
    source_record_id: str
    collection_run_id: UUID
    run_status: str
    run_completeness: str
    observation_id: UUID
    observed_at: datetime
    display_name: str
    data: dict[str, Any]


@dataclass(frozen=True)
class AssetView:
    id: UUID
    display_name: str
    kind: str
    created_at: datetime
    identifiers: tuple[IdentifierView, ...]
    records: tuple[SourceRecordView, ...]


def list_assets(
    connection: Connection, *, limit: int = 50, after: UUID | None = None
) -> list[AssetView]:
    """Return one page of active assets ordered by ID. Pass the last ID as ``after``."""
    if not 1 <= limit <= MAX_PAGE:
        raise ValueError(f"limit must be between 1 and {MAX_PAGE}")
    assets = connection.execute(
        text(
            """
            SELECT id, display_name, kind, created_at FROM asset
            WHERE retired_at IS NULL AND (CAST(:after AS uuid) IS NULL OR id > :after)
            ORDER BY id LIMIT :limit
            """
        ),
        {"after": after, "limit": limit},
    ).all()
    ids = [row.id for row in assets]
    if not ids:
        return []

    identifiers: dict[UUID, list[IdentifierView]] = {asset_id: [] for asset_id in ids}
    for row in connection.execute(
        text(
            """
            SELECT asset_id, kind, namespace, value, strong FROM asset_identifier
            WHERE asset_id = ANY(:ids) ORDER BY asset_id, kind, namespace, value
            """
        ),
        {"ids": ids},
    ):
        identifiers[row.asset_id].append(
            IdentifierView(row.kind, row.namespace, row.value, row.strong)
        )

    records: dict[UUID, list[SourceRecordView]] = {asset_id: [] for asset_id in ids}
    for row in connection.execute(
        text(
            """
            SELECT * FROM (
                SELECT DISTINCT ON (o.asset_id, r.source_instance_id, o.source_record_id)
                       o.asset_id, r.source_instance_id, s.name AS source_name,
                       s.kind AS source_kind, o.source_record_id, r.id AS run_id,
                       r.status, r.completeness, o.id AS observation_id, o.observed_at,
                       o.payload
                FROM observation o
                JOIN collection_run r ON r.id = o.collection_run_id
                JOIN source_instance s ON s.id = r.source_instance_id
                WHERE o.asset_id = ANY(:ids)
                ORDER BY o.asset_id, r.source_instance_id, o.source_record_id,
                         o.observed_at DESC, o.recorded_at DESC, o.id DESC
            ) current
            ORDER BY asset_id, source_name, source_record_id
            """
        ),
        {"ids": ids},
    ):
        payload = row.payload
        records[row.asset_id].append(
            SourceRecordView(
                source_instance_id=row.source_instance_id,
                source_name=row.source_name,
                source_kind=row.source_kind,
                source_record_id=row.source_record_id,
                collection_run_id=row.run_id,
                run_status=row.status,
                run_completeness=row.completeness,
                observation_id=row.observation_id,
                observed_at=row.observed_at,
                display_name=str(payload.get("display_name", "")),
                data=dict(payload.get("data", {})),
            )
        )

    return [
        AssetView(
            id=row.id,
            display_name=row.display_name,
            kind=row.kind,
            created_at=row.created_at,
            identifiers=tuple(identifiers[row.id]),
            records=tuple(records[row.id]),
        )
        for row in assets
    ]
