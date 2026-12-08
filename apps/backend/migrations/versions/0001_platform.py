"""Establish the platform schema revision and verify pgvector provisioning."""

# SPDX-License-Identifier: AGPL-3.0-only
from alembic import op

revision = "0001_platform"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("SELECT '[1]'::vector")


def downgrade() -> None:
    # Database provisioning owns the extension and the service roles.
    pass
