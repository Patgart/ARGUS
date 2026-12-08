"""Record manual workflow decisions on the database clock (REV-DATABASE-005)."""

# SPDX-License-Identifier: AGPL-3.0-only
import sqlalchemy as sa
from alembic import op

revision = "0005_finding_decided_at"
down_revision = "0004_audit_event"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Server time of the latest manual status change. Evidence is ordered against it by the
    # collection run's start time, which is also server time, never by source timestamps.
    op.add_column("finding", sa.Column("decided_at", sa.DateTime(timezone=True)))


def downgrade() -> None:
    op.drop_column("finding", "decided_at")
