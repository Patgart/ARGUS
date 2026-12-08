# SPDX-License-Identifier: AGPL-3.0-only
"""Database-clock and observation provenance checks for ingestion."""

from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy import Connection, text

MAX_SOURCE_CLOCK_SKEW = timedelta(minutes=5)


def validate_observed_at(connection: Connection, observed_at: datetime) -> None:
    if observed_at.utcoffset() is None:
        raise ValueError("Observation time must include a time zone")
    now: datetime = connection.execute(text("SELECT clock_timestamp()")).scalar_one()
    if observed_at > now + MAX_SOURCE_CLOCK_SKEW:
        raise ValueError("Observation time exceeds the allowed future clock skew")


def require_observation_match(
    connection: Connection, observation_id: UUID, run_id: UUID, asset_id: UUID, at: datetime
) -> None:
    matches = connection.execute(
        text(
            """
            SELECT 1 FROM observation
            WHERE id = :id AND collection_run_id = :run AND asset_id = :asset
              AND observed_at = :at
            """
        ),
        {"id": observation_id, "run": run_id, "asset": asset_id, "at": at},
    ).scalar_one_or_none()
    if matches is None:
        raise ValueError("Observation must match the finding asset, collection run and time")
