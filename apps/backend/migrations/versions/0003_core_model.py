"""Core data model: provenance, assets, vulnerabilities, findings and evidence (ADR 0004)."""

# SPDX-License-Identifier: AGPL-3.0-only
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from argus.schema import grant_statement, revoke_statement

revision = "0003_core_model"
down_revision = "0002_runtime_grants"
branch_labels = None
depends_on = None

NOW = sa.text("now()")
UUID_DEFAULT = sa.text("gen_random_uuid()")

# Runtime privileges per table. Evidence, observations and events are append-only: the runtime
# role can insert and read them but never update or delete. No table grants DELETE.
GRANTS = {
    "source_instance": ["SELECT", "INSERT", "UPDATE"],
    "collection_run": ["SELECT", "INSERT", "UPDATE"],
    "asset": ["SELECT", "INSERT", "UPDATE"],
    "asset_identifier": ["SELECT", "INSERT", "UPDATE"],
    "observation": ["SELECT", "INSERT"],
    "vulnerability": ["SELECT", "INSERT", "UPDATE"],
    "finding": ["SELECT", "INSERT", "UPDATE"],
    "finding_evidence": ["SELECT", "INSERT"],
    "finding_event": ["SELECT", "INSERT"],
}


def _id() -> sa.Column[object]:
    return sa.Column("id", sa.Uuid, primary_key=True, server_default=UUID_DEFAULT)


def _check(column: str, values: list[str], name: str) -> sa.CheckConstraint:
    allowed = ", ".join(f"'{value}'" for value in values)
    return sa.CheckConstraint(f"{column} IN ({allowed})", name=name)


def upgrade() -> None:
    op.create_table(
        "source_instance",
        _id(),
        sa.Column("kind", sa.Text, nullable=False),
        sa.Column("name", sa.Text, nullable=False, unique=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=NOW),
    )
    op.create_table(
        "collection_run",
        _id(),
        sa.Column(
            "source_instance_id", sa.Uuid, sa.ForeignKey("source_instance.id"), nullable=False
        ),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False, server_default=NOW),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("status", sa.Text, nullable=False, server_default="running"),
        sa.Column("completeness", sa.Text, nullable=False, server_default="unknown"),
        # Declared scope, e.g. {"networks": [...], "routing_domain": "...", "assets": [...]}.
        sa.Column("scope", postgresql.JSONB, nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("error_summary", sa.Text),
        _check("status", ["running", "succeeded", "failed", "cancelled"], "ck_run_status"),
        _check("completeness", ["complete", "partial", "unknown"], "ck_run_completeness"),
        sa.CheckConstraint("status = 'running' OR finished_at IS NOT NULL", name="ck_run_finished"),
        sa.CheckConstraint(
            "completeness <> 'complete' OR status = 'succeeded'", name="ck_run_complete_success"
        ),
    )
    op.create_index(
        "ix_collection_run_source_started", "collection_run", ["source_instance_id", "started_at"]
    )
    op.create_table(
        "asset",
        _id(),
        sa.Column("display_name", sa.Text, nullable=False),
        sa.Column("kind", sa.Text, nullable=False, server_default="unknown"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=NOW),
        sa.Column("retired_at", sa.DateTime(timezone=True)),
    )
    op.create_table(
        "asset_identifier",
        _id(),
        sa.Column("asset_id", sa.Uuid, sa.ForeignKey("asset.id"), nullable=False),
        sa.Column("kind", sa.Text, nullable=False),
        sa.Column("namespace", sa.Text, nullable=False, server_default=""),
        sa.Column("value", sa.Text, nullable=False),
        sa.Column("strong", sa.Boolean, nullable=False),
        sa.Column(
            "source_instance_id", sa.Uuid, sa.ForeignKey("source_instance.id"), nullable=False
        ),
        sa.Column("first_seen", sa.DateTime(timezone=True), nullable=False, server_default=NOW),
        sa.Column("last_seen", sa.DateTime(timezone=True), nullable=False, server_default=NOW),
        _check(
            "kind",
            [
                "source_record",
                "serial_number",
                "hardware_uuid",
                "cloud_instance",
                "mac",
                "ip",
                "fqdn",
                "hostname",
            ],
            "ck_identifier_kind",
        ),
        sa.CheckConstraint(
            "strong = (kind IN ('source_record', 'serial_number', 'hardware_uuid', "
            "'cloud_instance'))",
            name="ck_identifier_strength",
        ),
        sa.CheckConstraint("kind <> 'ip' OR namespace <> ''", name="ck_identifier_ip_namespace"),
        sa.UniqueConstraint(
            "asset_id", "kind", "namespace", "value", name="uq_identifier_per_asset"
        ),
    )
    # A strong identifier belongs to exactly one asset. Weak identifiers may repeat.
    op.create_index(
        "uq_identifier_strong",
        "asset_identifier",
        ["kind", "namespace", "value"],
        unique=True,
        postgresql_where=sa.text("strong"),
    )
    op.create_index("ix_identifier_lookup", "asset_identifier", ["kind", "value"])
    op.create_table(
        "observation",
        _id(),
        sa.Column("collection_run_id", sa.Uuid, sa.ForeignKey("collection_run.id"), nullable=False),
        sa.Column("asset_id", sa.Uuid, sa.ForeignKey("asset.id")),
        sa.Column("source_record_id", sa.Text, nullable=False),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False, server_default=NOW),
        sa.Column("payload", postgresql.JSONB, nullable=False),
        sa.Column("payload_sha256", sa.Text, nullable=False),
        sa.UniqueConstraint(
            "collection_run_id",
            "source_record_id",
            "payload_sha256",
            name="uq_observation_idempotent",
        ),
    )
    op.create_index("ix_observation_asset", "observation", ["asset_id", "observed_at"])
    op.create_table(
        "vulnerability",
        _id(),
        sa.Column("scheme", sa.Text, nullable=False),
        sa.Column("identifier", sa.Text, nullable=False),
        sa.Column("title", sa.Text),
        sa.UniqueConstraint("scheme", "identifier", name="uq_vulnerability_identifier"),
    )
    op.create_table(
        "finding",
        _id(),
        sa.Column("asset_id", sa.Uuid, sa.ForeignKey("asset.id"), nullable=False),
        sa.Column("vulnerability_id", sa.Uuid, sa.ForeignKey("vulnerability.id"), nullable=False),
        # Affected component instance, e.g. "pkg:deb/debian/openssl" or "tcp/443". Empty when
        # the vulnerability applies to the asset as a whole.
        sa.Column("component_key", sa.Text, nullable=False, server_default=""),
        sa.Column("status", sa.Text, nullable=False),
        sa.Column("confidence", sa.Text, nullable=False),
        sa.Column("first_seen", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_seen", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status_changed_at", sa.DateTime(timezone=True), nullable=False),
        _check(
            "status",
            [
                "open",
                "pending_verification",
                "resolved",
                "mitigated",
                "risk_accepted",
                "false_positive",
                "not_applicable",
            ],
            "ck_finding_status",
        ),
        _check("confidence", ["confirmed", "suspected", "unknown"], "ck_finding_confidence"),
        sa.UniqueConstraint(
            "asset_id", "vulnerability_id", "component_key", name="uq_finding_instance"
        ),
    )
    op.create_index("ix_finding_status", "finding", ["status", "last_seen"])
    op.create_table(
        "finding_evidence",
        _id(),
        sa.Column("finding_id", sa.Uuid, sa.ForeignKey("finding.id"), nullable=False),
        sa.Column("collection_run_id", sa.Uuid, sa.ForeignKey("collection_run.id"), nullable=False),
        sa.Column("observation_id", sa.Uuid, sa.ForeignKey("observation.id")),
        sa.Column("kind", sa.Text, nullable=False),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False, server_default=NOW),
        sa.Column(
            "detail", postgresql.JSONB, nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        _check("kind", ["present", "absent", "inconclusive"], "ck_evidence_kind"),
    )
    op.create_index("ix_evidence_finding", "finding_evidence", ["finding_id", "observed_at"])
    op.create_table(
        "finding_event",
        _id(),
        # Total order of events; timestamps are equal within one transaction.
        sa.Column("seq", sa.BigInteger, sa.Identity(always=True), nullable=False, unique=True),
        sa.Column("finding_id", sa.Uuid, sa.ForeignKey("finding.id"), nullable=False),
        sa.Column("at", sa.DateTime(timezone=True), nullable=False, server_default=NOW),
        sa.Column("from_status", sa.Text),
        sa.Column("to_status", sa.Text, nullable=False),
        sa.Column("reason", sa.Text, nullable=False),
        sa.Column("actor_kind", sa.Text, nullable=False),
        sa.Column("actor_id", sa.Text, nullable=False),
        sa.Column("collection_run_id", sa.Uuid, sa.ForeignKey("collection_run.id")),
        _check("actor_kind", ["user", "system", "ai"], "ck_event_actor"),
    )
    op.create_index("ix_event_finding", "finding_event", ["finding_id", "at"])
    for table, privileges in GRANTS.items():
        op.execute(grant_statement(table, privileges))


def downgrade() -> None:
    for table in reversed(list(GRANTS)):
        op.execute(revoke_statement(table))
        op.drop_table(table)
