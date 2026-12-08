# SPDX-License-Identifier: AGPL-3.0-only
"""Disposable PostgreSQL environment for integration tests.

Set ``ARGUS_TEST_DATABASE_ADMIN_URL`` to a superuser URL of a throwaway PostgreSQL server with
pgvector, for example the CI service container. The fixture refuses non-loopback hosts because
it drops and recreates the ``argus`` and ``argus_migrator`` roles and the ``argus_it`` database.
"""

import os
import secrets
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from psycopg import sql
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[3]
BACKEND = Path(__file__).resolve().parents[1]
BOOTSTRAP = ROOT / "deployment" / "postgres" / "bootstrap.sql"
DATABASE = "argus_it"
LOOPBACK = {"localhost", "127.0.0.1", "::1"}


@dataclass(frozen=True)
class Cluster:
    host: str
    port: int
    admin_url: str
    app_password: str
    migration_password: str

    def env(self, user: str) -> dict[str, str]:
        password = self.app_password if user == "argus" else self.migration_password
        return {
            "ARGUS_DB_HOST": self.host,
            "ARGUS_DB_PORT": str(self.port),
            "ARGUS_DB_NAME": DATABASE,
            "ARGUS_DB_USER": user,
            "ARGUS_DB_PASSWORD": password,
        }

    def connect(self, user: str) -> psycopg.Connection[tuple[object, ...]]:
        env = self.env(user)
        return psycopg.connect(
            host=self.host,
            port=self.port,
            dbname=DATABASE,
            user=user,
            password=env["ARGUS_DB_PASSWORD"],
            autocommit=True,
        )


def render_bootstrap(app_password: str, migration_password: str) -> str:
    """Translate the psql bootstrap script verbatim apart from variables and database name."""
    lines = [line for line in BOOTSTRAP.read_text().splitlines() if not line.startswith("\\")]
    script = "\n".join(lines)
    script = script.replace(":'app_password'", f"'{app_password}'")
    script = script.replace(":'migration_password'", f"'{migration_password}'")
    return script.replace("DATABASE argus ", f"DATABASE {DATABASE} ")


def alembic(
    cluster: Cluster, monkeypatch: pytest.MonkeyPatch, *, upgrade: str = "", down: str = ""
) -> None:
    for key, value in cluster.env("argus_migrator").items():
        monkeypatch.setenv(key, value)
    config = Config(str(BACKEND / "alembic.ini"))
    if upgrade:
        command.upgrade(config, upgrade)
    if down:
        command.downgrade(config, down)


@pytest.fixture
def cluster() -> Iterator[Cluster]:
    admin_url = os.environ.get("ARGUS_TEST_DATABASE_ADMIN_URL")
    if not admin_url:
        pytest.skip("ARGUS_TEST_DATABASE_ADMIN_URL is not set")
    url = make_url(admin_url)
    if url.host not in LOOPBACK:
        pytest.fail("Integration tests only run against a loopback PostgreSQL server")
    host, port = url.host or "127.0.0.1", url.port or 5432
    # Hex secrets contain no quote characters, so literal substitution is safe.
    cluster = Cluster(host, port, admin_url, secrets.token_hex(16), secrets.token_hex(16))
    admin = dict(host=host, port=port, user=url.username, password=url.password)
    with psycopg.connect(dbname=url.database or "postgres", autocommit=True, **admin) as conn:
        conn.execute(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(DATABASE))
        )
        conn.execute("DROP ROLE IF EXISTS argus, argus_migrator")
        conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(DATABASE)))
    with psycopg.connect(dbname=DATABASE, autocommit=True, **admin) as conn:
        conn.execute(render_bootstrap(cluster.app_password, cluster.migration_password).encode())
    yield cluster
    with psycopg.connect(dbname=url.database or "postgres", autocommit=True, **admin) as conn:
        conn.execute(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(DATABASE))
        )
        conn.execute("DROP ROLE IF EXISTS argus, argus_migrator")
