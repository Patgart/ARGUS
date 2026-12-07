# SPDX-License-Identifier: AGPL-3.0-only
"""Persist findings, evidence and lifecycle events (ADR 0004).

Every call runs inside the caller's transaction and locks the finding row, so concurrent
collections of the same finding serialise. Run status and completeness are read from the
database rather than trusted from the caller.
"""

import json
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import Connection, text

from argus.domain.audit import Actor, AuditRecord, record_audit
from argus.domain.lifecycle import (
    ActorKind,
    Completeness,
    Confidence,
    FindingState,
    RunContext,
    RunStatus,
    Status,
    Transition,
    TransitionError,
    on_absent,
    on_detected,
    on_manual,
)
from argus.domain.provenance import require_observation_match, validate_observed_at

SYSTEM_ACTOR = "argus.lifecycle"


@dataclass(frozen=True)
class Detection:
    asset_id: UUID
    vulnerability_id: UUID
    confidence: Confidence
    observed_at: datetime
    component_key: str = ""
    observation_id: UUID | None = None
    detail: dict[str, Any] = field(default_factory=dict)


def record_detection(connection: Connection, run_id: UUID, detection: Detection) -> Transition:
    """Record that a source reported the vulnerability on the asset component."""
    validate_observed_at(connection, detection.observed_at)
    if detection.observation_id is not None:
        require_observation_match(
            connection, detection.observation_id, run_id, detection.asset_id, detection.observed_at
        )
    initial = on_detected(None, detection.confidence)
    inserted = connection.execute(
        text(
            """
            INSERT INTO finding (asset_id, vulnerability_id, component_key, status, confidence,
                                 first_seen, last_seen, status_changed_at)
            VALUES (:asset, :vulnerability, :component, :status, :confidence, :at, :at, :at)
            ON CONFLICT ON CONSTRAINT uq_finding_instance DO NOTHING
            RETURNING id
            """
        ),
        {
            "asset": detection.asset_id,
            "vulnerability": detection.vulnerability_id,
            "component": detection.component_key,
            "status": initial.state.status.value,
            "confidence": initial.state.confidence.value,
            "at": detection.observed_at,
        },
    ).scalar_one_or_none()
    if inserted is not None:
        finding_id, transition, previous = inserted, initial, None
    else:
        finding_id, current, changed_at, decided_at = _lock(connection, detection)
        transition = on_detected(current, detection.confidence)
        if current.status is Status.PENDING_VERIFICATION and not _run_follows(
            connection, run_id, decided_at
        ):
            transition = Transition(current, False, "detection predates the verification request")
        elif current.status is Status.RESOLVED:
            latest_absence = connection.execute(
                text(
                    "SELECT max(observed_at) FROM finding_evidence "
                    "WHERE finding_id = :id AND kind = 'absent'"
                ),
                {"id": finding_id},
            ).scalar_one()
            if detection.observed_at < max(changed_at, latest_absence or changed_at):
                transition = Transition(current, False, "detection predates conclusive absence")
        previous = current.status.value
        _update(connection, finding_id, transition, detection.observed_at)
    _evidence(
        connection,
        finding_id,
        run_id,
        "present",
        detection.observed_at,
        detection.observation_id,
        detection.detail,
    )
    if transition.changed and (previous is None or previous != transition.state.status.value):
        _event(connection, finding_id, previous, transition, run_id)
    return transition


def record_absence(
    connection: Connection,
    run_id: UUID,
    finding_id: UUID,
    observed_at: datetime,
    *,
    covers_asset: bool,
    detects_vulnerability: bool,
) -> Transition:
    """Record that a collection run did not report an existing finding."""
    validate_observed_at(connection, observed_at)
    run = connection.execute(
        text("SELECT status, completeness FROM collection_run WHERE id = :id"), {"id": run_id}
    ).one()
    context = RunContext(
        RunStatus(run.status), Completeness(run.completeness), covers_asset, detects_vulnerability
    )
    row = connection.execute(
        text(
            "SELECT status, confidence, last_seen, decided_at FROM finding "
            "WHERE id = :id FOR UPDATE"
        ),
        {"id": finding_id},
    ).one()
    current = FindingState(*_state(row.status, row.confidence))
    transition = on_absent(current, context)
    if transition.changed and (
        observed_at <= row.last_seen or not _run_follows(connection, run_id, row.decided_at)
    ):
        transition = Transition(current, False, "absence is not newer than the finding state")
    kind = "absent" if context.conclusive else "inconclusive"
    _evidence(
        connection, finding_id, run_id, kind, observed_at, None, {"reason": transition.reason}
    )
    if transition.changed:
        connection.execute(
            text("UPDATE finding SET status = :status, status_changed_at = :at WHERE id = :id"),
            {"status": transition.state.status.value, "at": observed_at, "id": finding_id},
        )
        _event(connection, finding_id, current.status.value, transition, run_id)
    return transition


def change_status(
    connection: Connection,
    finding_id: UUID,
    target: Status,
    actor: Actor,
    justification: str,
    request_id: UUID | None = None,
) -> Transition:
    """Apply a manual workflow change and audit it in the same transaction.

    Refused changes are audited as ``denied`` and re-raised; the caller decides whether to
    commit the denial record.
    """
    row = connection.execute(
        text("SELECT status, confidence FROM finding WHERE id = :id FOR UPDATE"), {"id": finding_id}
    ).one()
    current = FindingState(*_state(row.status, row.confidence))
    audit = AuditRecord(
        actor=actor,
        action="finding.status.change",
        target_type="finding",
        target_id=str(finding_id),
        outcome="success",
        request_id=request_id,
        detail={"from": current.status.value, "to": target.value, "justification": justification},
    )
    try:
        transition = on_manual(current, target, actor.kind, justification)
    except TransitionError as error:
        denied = replace(audit, outcome="denied", detail={**audit.detail, "error": str(error)})
        record_audit(connection, denied)
        raise
    if transition.changed:
        connection.execute(
            text(
                "UPDATE finding SET status = :status, "
                "status_changed_at = GREATEST(status_changed_at, clock_timestamp()), "
                "decided_at = clock_timestamp() WHERE id = :id"
            ),
            {"status": transition.state.status.value, "id": finding_id},
        )
        connection.execute(
            text(
                """
                INSERT INTO finding_event
                  (finding_id, from_status, to_status, reason, actor_kind, actor_id)
                VALUES (:finding, :from_status, :to_status, :reason, :actor_kind, :actor)
                """
            ),
            {
                "finding": finding_id,
                "from_status": current.status.value,
                "to_status": transition.state.status.value,
                "reason": transition.reason,
                "actor_kind": actor.kind.value,
                "actor": actor.id,
            },
        )
    record_audit(connection, audit)
    return transition


def _state(status: str, confidence: str) -> tuple[Status, Confidence]:
    return Status(status), Confidence(confidence)


def _run_follows(connection: Connection, run_id: UUID, decided_at: datetime | None) -> bool:
    """Whether a run started after the latest manual decision, compared on the server clock.

    Source timestamps come from scanner and agent clocks, which can be skewed against the
    database clock that stamps manual decisions (REV-DATABASE-005).
    """
    if decided_at is None:
        return True
    started: datetime = connection.execute(
        text("SELECT started_at FROM collection_run WHERE id = :id"), {"id": run_id}
    ).scalar_one()
    return started > decided_at


def _lock(
    connection: Connection, detection: Detection
) -> tuple[UUID, FindingState, datetime, datetime | None]:
    row = connection.execute(
        text(
            """
            SELECT id, status, confidence, status_changed_at, decided_at FROM finding
            WHERE asset_id = :asset AND vulnerability_id = :vulnerability
              AND component_key = :component
            FOR UPDATE
            """
        ),
        {
            "asset": detection.asset_id,
            "vulnerability": detection.vulnerability_id,
            "component": detection.component_key,
        },
    ).one()
    state = FindingState(*_state(row.status, row.confidence))
    return row.id, state, row.status_changed_at, row.decided_at


def _update(connection: Connection, finding_id: UUID, transition: Transition, at: datetime) -> None:
    connection.execute(
        text(
            """
            UPDATE finding SET
              confidence = :confidence,
              first_seen = LEAST(first_seen, :at),
              last_seen = GREATEST(last_seen, :at),
              status_changed_at = CASE WHEN status <> :status THEN :at ELSE status_changed_at END,
              status = :status
            WHERE id = :id
            """
        ),
        {
            "status": transition.state.status.value,
            "confidence": transition.state.confidence.value,
            "at": at,
            "id": finding_id,
        },
    )


def _evidence(
    connection: Connection,
    finding_id: UUID,
    run_id: UUID,
    kind: str,
    observed_at: datetime,
    observation_id: UUID | None,
    detail: dict[str, Any],
) -> None:
    connection.execute(
        text(
            """
            INSERT INTO finding_evidence
              (finding_id, collection_run_id, observation_id, kind, observed_at, detail)
            VALUES (:finding, :run, :observation, :kind, :at, CAST(:detail AS jsonb))
            """
        ),
        {
            "finding": finding_id,
            "run": run_id,
            "observation": observation_id,
            "kind": kind,
            "at": observed_at,
            "detail": json.dumps(detail),
        },
    )


def _event(
    connection: Connection,
    finding_id: UUID,
    previous: str | None,
    transition: Transition,
    run_id: UUID | None,
) -> None:
    connection.execute(
        text(
            """
            INSERT INTO finding_event
              (finding_id, from_status, to_status, reason, actor_kind, actor_id, collection_run_id)
            VALUES (:finding, :from_status, :to_status, :reason, :actor_kind, :actor, :run)
            """
        ),
        {
            "finding": finding_id,
            "from_status": previous,
            "to_status": transition.state.status.value,
            "reason": transition.reason,
            "actor_kind": ActorKind.SYSTEM.value,
            "actor": SYSTEM_ACTOR,
            "run": run_id,
        },
    )
