# SPDX-License-Identifier: AGPL-3.0-only
import pytest

from argus.schema import expected_heads, grant_statement, revoke_statement


def test_grant_statement_is_explicit_and_sorted() -> None:
    assert grant_statement("finding", ["update", "select"]) == (
        "GRANT SELECT, UPDATE ON TABLE finding TO argus"
    )
    assert revoke_statement("finding") == "REVOKE ALL ON TABLE finding FROM argus"


@pytest.mark.parametrize(
    ("table", "privileges"),
    [
        ("finding; DROP TABLE asset", ["SELECT"]),
        ("Finding", ["SELECT"]),
        ("finding", ["ALL"]),
        ("finding", ["TRUNCATE"]),
        ("finding", []),
    ],
)
def test_grant_statement_rejects_unsafe_input(table: str, privileges: list[str]) -> None:
    with pytest.raises(ValueError):
        grant_statement(table, privileges)


def test_build_has_a_single_migration_head() -> None:
    assert len(expected_heads()) == 1
