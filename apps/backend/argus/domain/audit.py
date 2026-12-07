# SPDX-License-Identifier: AGPL-3.0-only
"""Append-only audit trail (ARGUS-024).

Write audit records in the same transaction as the change they describe, so an action and its
audit record commit or roll back together. The runtime role can insert and read audit records
but cannot change or delete them.
"""

import json
from dataclasses import dataclass, field
from typing import Any, Literal
from uuid import UUID

from sqlalchemy import Connection, text

from argus.domain.lifecycle import ActorKind

Outcome = Literal["success", "denied", "failed"]


@dataclass(frozen=True)
class Actor:
    kind: ActorKind
    id: str


@dataclass(frozen=True)
class AuditRecord:
    actor: Actor
    action: str
    target_type: str
    target_id: str
    outcome: Outcome
    request_id: UUID | None = None
    detail: dict[str, Any] = field(default_factory=dict)


def record_audit(connection: Connection, record: AuditRecord) -> None:
    connection.execute(
        text(
            """
            INSERT INTO audit_event (actor_kind, actor_id, action, target_type, target_id,
                                     outcome, request_id, detail)
            VALUES (:kind, :actor, :action, :target_type, :target_id, :outcome, :request,
                    CAST(:detail AS jsonb))
            """
        ),
        {
            "kind": record.actor.kind.value,
            "actor": record.actor.id,
            "action": record.action,
            "target_type": record.target_type,
            "target_id": record.target_id,
            "outcome": record.outcome,
            "request": record.request_id,
            "detail": json.dumps(record.detail, default=str),
        },
    )
