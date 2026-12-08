"""Append-only audit trail for security-relevant actions."""

# SPDX-License-Identifier: AGPL-3.0-only
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from argus.schema import grant_statement, revoke_statement

revision = "0004_audit_event"
down_revision = "0003_core_model"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "audit_event",
        sa.Column("id", sa.Uuid, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("seq", sa.BigInteger, sa.Identity(always=True), nullable=False, unique=True),
        sa.Column(
            "at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")
        ),
        sa.Column("actor_kind", sa.Text, nullable=False),
        sa.Column("actor_id", sa.Text, nullable=False),
        sa.Column("action", sa.Text, nullable=False),
        sa.Column("target_type", sa.Text, nullable=False),
        sa.Column("target_id", sa.Text, nullable=False),
        sa.Column("outcome", sa.Text, nullable=False),
        sa.Column("request_id", sa.Uuid),
        sa.Column(
            "detail", postgresql.JSONB, nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        sa.CheckConstraint("actor_kind IN ('user', 'system', 'ai')", name="ck_audit_actor"),
        sa.CheckConstraint("outcome IN ('success', 'denied', 'failed')", name="ck_audit_outcome"),
    )
    op.create_index("ix_audit_target", "audit_event", ["target_type", "target_id", "at"])
    op.create_index("ix_audit_actor", "audit_event", ["actor_kind", "actor_id", "at"])
    op.execute(grant_statement("audit_event", ["SELECT", "INSERT"]))


def downgrade() -> None:
    op.execute(revoke_statement("audit_event"))
    op.drop_table("audit_event")
