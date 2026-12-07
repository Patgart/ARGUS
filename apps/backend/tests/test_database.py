# SPDX-License-Identifier: AGPL-3.0-only
"""PostgreSQL integration tests. Skipped unless ARGUS_TEST_DATABASE_ADMIN_URL is set."""

import psycopg
import pytest

from argus.schema import expected_heads
from argus.service import Dependencies
from tests.postgres import Cluster, alembic

APPLICATION_TABLES = """
    SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'public' AND c.relkind IN ('r', 'p')
"""


def test_migrations_upgrade_downgrade_and_reupgrade(
    cluster: Cluster, monkeypatch: pytest.MonkeyPatch
) -> None:
    alembic(cluster, monkeypatch, upgrade="head")
    alembic(cluster, monkeypatch, down="base")
    alembic(cluster, monkeypatch, upgrade="head")
    with cluster.connect("argus") as conn:
        heads = {row[0] for row in conn.execute("SELECT version_num FROM alembic_version")}
    assert heads == set(expected_heads())


def test_every_application_table_is_granted_to_the_runtime_role(
    cluster: Cluster, monkeypatch: pytest.MonkeyPatch
) -> None:
    alembic(cluster, monkeypatch, upgrade="head")
    with cluster.connect("argus_migrator") as conn:
        tables = [row[0] for row in conn.execute(APPLICATION_TABLES)]
        missing = [
            table
            for table in tables
            if not conn.execute(
                "SELECT has_table_privilege('argus', %s, 'SELECT')", (f"public.{table}",)
            ).fetchone()[0]  # type: ignore[index]
        ]
    assert "alembic_version" in tables
    assert missing == []


def test_runtime_role_cannot_change_the_schema(
    cluster: Cluster, monkeypatch: pytest.MonkeyPatch
) -> None:
    alembic(cluster, monkeypatch, upgrade="head")
    with cluster.connect("argus") as conn:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("CREATE TABLE runtime_probe (id int)")
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("DELETE FROM alembic_version")


def test_readiness_detects_schema_revision(
    cluster: Cluster, monkeypatch: pytest.MonkeyPatch
) -> None:
    alembic(cluster, monkeypatch, upgrade="0001_platform")
    alembic(cluster, monkeypatch, upgrade="head")
    for key, value in cluster.env("argus").items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("ARGUS_BROKER_PASSWORD", "synthetic-unused")
    services = Dependencies()
    try:
        assert services.readiness()["schema"] == "ok"
        alembic(cluster, monkeypatch, down="0001_platform")
        # Before 0002 the runtime role cannot even read the revision table.
        assert services.readiness()["schema"] == "unavailable"
        assert services.readiness()["database"] == "ok"
    finally:
        services.close()
