# SPDX-License-Identifier: AGPL-3.0-only
"""Schema helpers shared by Alembic revisions and the API readiness check."""

import re
from collections.abc import Iterable
from functools import cache
from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory

RUNTIME_ROLE = "argus"
MIGRATIONS = Path(__file__).resolve().parent.parent / "migrations"
_IDENTIFIER = re.compile(r"^[a-z_][a-z0-9_]{0,62}$")
_PRIVILEGES = frozenset({"SELECT", "INSERT", "UPDATE", "DELETE"})


def _identifier(value: str) -> str:
    if not _IDENTIFIER.fullmatch(value):
        raise ValueError(f"Unsafe SQL identifier: {value!r}")
    return value


def grant_statement(table: str, privileges: Iterable[str], role: str = RUNTIME_ROLE) -> str:
    """Return a GRANT for the runtime role on one table.

    Every revision that creates a table must call this (through ``grant_runtime``) with the
    smallest privilege set the API needs. The integration tests fail when a table lacks a grant.
    """
    requested = sorted({privilege.upper() for privilege in privileges})
    if not requested or not set(requested) <= _PRIVILEGES:
        raise ValueError(f"Unsupported privileges: {requested}")
    return f"GRANT {', '.join(requested)} ON TABLE {_identifier(table)} TO {_identifier(role)}"


def revoke_statement(table: str, role: str = RUNTIME_ROLE) -> str:
    return f"REVOKE ALL ON TABLE {_identifier(table)} FROM {_identifier(role)}"


@cache
def expected_heads() -> frozenset[str]:
    """Alembic heads shipped with this build of the application."""
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS))
    return frozenset(ScriptDirectory.from_config(config).get_heads())
