# SPDX-License-Identifier: AGPL-3.0-only
"""Current inventory precedence and provenance under the runtime role (ARGUS-005)."""

from dataclasses import replace
from datetime import timedelta

import pytest
from sqlalchemy import Engine, text

from argus.domain.identity import Identifier, IdentifierKind
from argus.domain.inventory import ingest_observation
from argus.domain.inventory_view import list_assets
from tests.test_inventory_db import inventory_engine, sample, source_run  # noqa: F401

SERIAL = Identifier(IdentifierKind.SERIAL_NUMBER, "fixture-serial-1", "vendor")


def test_latest_source_time_wins_and_late_arrivals_do_not(inventory_engine: Engine) -> None:  # noqa: F811
    with inventory_engine.begin() as c:
        source, run = source_run(c, "cmdb")
        first = sample(c, SERIAL)
        ingest_observation(c, source, run, first)
    later = replace(first, observed_at=first.observed_at + timedelta(seconds=2), data={"v": 2})
    late = replace(first, observed_at=first.observed_at + timedelta(seconds=1), data={"v": 3})
    for record in (later, late):  # the late record arrives last but was observed earlier
        with inventory_engine.begin() as c:
            ingest_observation(c, source, run, record)

    with inventory_engine.connect() as c:
        assert c.execute(text("SELECT count(*) FROM observation")).scalar_one() == 3
        (asset,) = list_assets(c)
    (current,) = asset.records
    assert current.data == {"v": 2}
    assert current.observed_at == later.observed_at
    assert (current.source_name, current.source_kind) == ("cmdb", "fixture")
    assert (current.collection_run_id, current.run_status) == (run, "running")
    assert {(i.kind, i.strong) for i in asset.identifiers} >= {
        ("serial_number", True),
        ("source_record", True),
    }


def test_equal_times_resolve_to_one_stable_winner(inventory_engine: Engine) -> None:  # noqa: F811
    with inventory_engine.begin() as c:
        source, run = source_run(c, "scanner")
        record = sample(c, SERIAL)
        ids = [
            ingest_observation(c, source, run, replace(record, data={"v": n})).observation_id
            for n in range(3)
        ]  # one transaction: equal observed_at and recorded_at
    winners = set()
    for _ in range(3):
        with inventory_engine.connect() as c:
            (asset,) = list_assets(c)
        winners.add(asset.records[0].observation_id)
    assert winners == {max(ids)}


def test_sources_stay_separate_and_pages_are_stable(inventory_engine: Engine) -> None:  # noqa: F811
    with inventory_engine.begin() as c:
        cmdb, cmdb_run = source_run(c, "cmdb")
        cloud, cloud_run = source_run(c, "cloud")
        shared = ingest_observation(c, cmdb, cmdb_run, sample(c, SERIAL))
        ingest_observation(c, cloud, cloud_run, replace(sample(c, SERIAL), data={"region": "x"}))
        for n in range(3):
            other = Identifier(IdentifierKind.SERIAL_NUMBER, f"other-{n}", "vendor")
            ingest_observation(
                c, cmdb, cmdb_run, replace(sample(c, other), source_record_id=f"device-{n + 2}")
            )
        retired = ingest_observation(
            c,
            cmdb,
            cmdb_run,
            replace(
                sample(c, Identifier(IdentifierKind.SERIAL_NUMBER, "gone", "vendor")),
                source_record_id="device-gone",
            ),
        )
        c.execute(
            text("UPDATE asset SET retired_at = clock_timestamp() WHERE id = :id"),
            {"id": retired.asset_id},
        )

    with inventory_engine.connect() as c:
        everything = list_assets(c, limit=200)
        first = list_assets(c, limit=2)
        rest = list_assets(c, limit=2, after=first[-1].id)
        tail = list_assets(c, limit=2, after=rest[-1].id)
        with pytest.raises(ValueError, match="limit"):
            list_assets(c, limit=0)
    assert [a.id for a in first + rest + tail] == [a.id for a in everything]
    assert len(everything) == 4 and retired.asset_id not in {a.id for a in everything}
    merged = next(a for a in everything if a.id == shared.asset_id)
    assert [r.source_name for r in merged.records] == ["cloud", "cmdb"]
