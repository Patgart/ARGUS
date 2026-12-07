# SPDX-License-Identifier: AGPL-3.0-only
"""Finding lifecycle rules (ADR 0002).

Pure functions: given the current finding state and a new fact, return the next state and the
reason. They never touch the database, so every rule is unit-testable and auditable.

Key guarantees:
- Absence only resolves a finding when the collection run succeeded, was complete, covered the
  asset and the source is able to detect the vulnerability. Anything else is inconclusive.
- Human decisions (risk accepted, false positive, mitigated, not applicable) are not overwritten
  by automated evidence.
- AI actors cannot change finding state. Nobody can set ``resolved`` by hand; a person requests
  verification and a complete collection resolves it.
"""

from dataclasses import dataclass
from enum import StrEnum


class Status(StrEnum):
    OPEN = "open"
    PENDING_VERIFICATION = "pending_verification"
    RESOLVED = "resolved"
    MITIGATED = "mitigated"
    RISK_ACCEPTED = "risk_accepted"
    FALSE_POSITIVE = "false_positive"
    NOT_APPLICABLE = "not_applicable"


class Confidence(StrEnum):
    """How certain the detection is; independent of the workflow status."""

    CONFIRMED = "confirmed"
    SUSPECTED = "suspected"
    UNKNOWN = "unknown"


class RunStatus(StrEnum):
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Completeness(StrEnum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    UNKNOWN = "unknown"


class ActorKind(StrEnum):
    USER = "user"
    SYSTEM = "system"
    AI = "ai"


HUMAN_DECISIONS = frozenset(
    {Status.MITIGATED, Status.RISK_ACCEPTED, Status.FALSE_POSITIVE, Status.NOT_APPLICABLE}
)
ACTIVE = frozenset({Status.OPEN, Status.PENDING_VERIFICATION})
MANUAL_TARGETS = HUMAN_DECISIONS | {Status.PENDING_VERIFICATION, Status.OPEN}
JUSTIFIED_TARGETS = frozenset({Status.RISK_ACCEPTED, Status.FALSE_POSITIVE, Status.NOT_APPLICABLE})
CONFIDENCE_RANK = {Confidence.UNKNOWN: 0, Confidence.SUSPECTED: 1, Confidence.CONFIRMED: 2}


class TransitionError(ValueError):
    """The requested transition is not permitted."""


@dataclass(frozen=True)
class FindingState:
    status: Status
    confidence: Confidence


@dataclass(frozen=True)
class RunContext:
    """What a collection run can prove about one finding."""

    status: RunStatus
    completeness: Completeness
    covers_asset: bool
    detects_vulnerability: bool

    @property
    def conclusive(self) -> bool:
        return (
            self.status is RunStatus.SUCCEEDED
            and self.completeness is Completeness.COMPLETE
            and self.covers_asset
            and self.detects_vulnerability
        )


@dataclass(frozen=True)
class Transition:
    state: FindingState
    changed: bool
    reason: str


def on_detected(current: FindingState | None, confidence: Confidence) -> Transition:
    """A source reports the vulnerability as present."""
    if current is None:
        return Transition(FindingState(Status.OPEN, confidence), True, "first detection")
    best = max(current.confidence, confidence, key=CONFIDENCE_RANK.__getitem__)
    if current.status in HUMAN_DECISIONS:
        state = FindingState(current.status, best)
        return Transition(state, state != current, "detected; human decision retained")
    if current.status is Status.RESOLVED:
        return Transition(
            FindingState(Status.OPEN, confidence), True, "reappeared after resolution"
        )
    if current.status is Status.PENDING_VERIFICATION:
        return Transition(
            FindingState(Status.OPEN, best), True, "verification failed: still present"
        )
    state = FindingState(Status.OPEN, best)
    return Transition(state, state != current, "detected again")


def on_absent(current: FindingState, run: RunContext) -> Transition:
    """A collection run did not report the vulnerability."""
    if not run.conclusive:
        return Transition(current, False, f"absence inconclusive: {_why_inconclusive(run)}")
    if current.status in ACTIVE:
        return Transition(
            FindingState(Status.RESOLVED, current.confidence), True, "absent in complete collection"
        )
    return Transition(current, False, "absent; status unaffected")


def on_manual(
    current: FindingState, target: Status, actor: ActorKind, justification: str
) -> Transition:
    """A person changes the workflow status."""
    if actor is not ActorKind.USER:
        raise TransitionError("Only users can change finding status manually")
    if target not in MANUAL_TARGETS:
        raise TransitionError(f"Status {target} cannot be set manually")
    if target in JUSTIFIED_TARGETS and not justification.strip():
        raise TransitionError(f"Status {target} requires a justification")
    if target is current.status:
        return Transition(current, False, "unchanged")
    if target is Status.PENDING_VERIFICATION and current.status not in ACTIVE | HUMAN_DECISIONS:
        raise TransitionError("Only open findings or human decisions can await verification")
    return Transition(FindingState(target, current.confidence), True, f"manual: {justification}")


def _why_inconclusive(run: RunContext) -> str:
    if run.status is not RunStatus.SUCCEEDED:
        return f"run {run.status}"
    if run.completeness is not Completeness.COMPLETE:
        return f"collection {run.completeness}"
    if not run.covers_asset:
        return "asset outside run scope"
    return "source cannot detect this vulnerability"
