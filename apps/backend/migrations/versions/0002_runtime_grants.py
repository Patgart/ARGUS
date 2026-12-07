"""Let the runtime role read the schema revision for readiness checks."""

# SPDX-License-Identifier: AGPL-3.0-only
from alembic import op

from argus.schema import grant_statement, revoke_statement

revision = "0002_runtime_grants"
down_revision = "0001_platform"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(grant_statement("alembic_version", ["SELECT"]))


def downgrade() -> None:
    op.execute(revoke_statement("alembic_version"))
