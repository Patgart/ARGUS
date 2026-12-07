# SPDX-License-Identifier: AGPL-3.0-only
import itertools

import pytest

from argus.domain.lifecycle import (
    HUMAN_DECISIONS,
    ActorKind,
    Completeness,
    Confidence,
    FindingState,
    RunContext,
    RunStatus,
    Status,
    TransitionError,
    on_absent,
    on_detected,
    on_manual,
)

OPEN = FindingState(Status.OPEN, Confidence.CONFIRMED)
CONCLUSIVE = RunContext(RunStatus.SUCCEEDED, Completeness.COMPLETE, True, True)


def test_first_detection_opens_finding() -> None:
    transition = on_detected(None, Confidence.SUSPECTED)
    assert transition.state == FindingState(Status.OPEN, Confidence.SUSPECTED)
    assert transition.changed


def test_conclusive_absence_resolves_active_findings() -> None:
    for status in (Status.OPEN, Status.PENDING_VERIFICATION):
        transition = on_absent(FindingState(status, Confidence.CONFIRMED), CONCLUSIVE)
        assert transition.state.status is Status.RESOLVED


@pytest.mark.parametrize(
    "run",
    [
        RunContext(status, completeness, covers, detects)
        for status, completeness, covers, detects in itertools.product(
            RunStatus, Completeness, (True, False), (True, False)
        )
        if not (
            status is RunStatus.SUCCEEDED
            and completeness is Completeness.COMPLETE
            and covers
            and detects
        )
    ],
)
def test_inconclusive_absence_never_resolves(run: RunContext) -> None:
    for status in Status:
        current = FindingState(status, Confidence.CONFIRMED)
        transition = on_absent(current, run)
        assert transition.state == current
        assert not transition.changed
        assert transition.reason.startswith("absence inconclusive")


def test_absence_does_not_override_human_decisions() -> None:
    for status in HUMAN_DECISIONS:
        current = FindingState(status, Confidence.CONFIRMED)
        assert on_absent(current, CONCLUSIVE).state == current


def test_reappearance_reopens_and_human_decisions_persist() -> None:
    resolved = FindingState(Status.RESOLVED, Confidence.CONFIRMED)
    assert on_detected(resolved, Confidence.CONFIRMED).state.status is Status.OPEN
    for status in HUMAN_DECISIONS:
        current = FindingState(status, Confidence.SUSPECTED)
        transition = on_detected(current, Confidence.CONFIRMED)
        assert transition.state.status is status
        assert transition.state.confidence is Confidence.CONFIRMED


def test_confidence_never_downgrades_on_detection() -> None:
    transition = on_detected(OPEN, Confidence.SUSPECTED)
    assert transition.state.confidence is Confidence.CONFIRMED
    assert not transition.changed


def test_verification_failure_reopens() -> None:
    pending = FindingState(Status.PENDING_VERIFICATION, Confidence.CONFIRMED)
    assert on_detected(pending, Confidence.CONFIRMED).state.status is Status.OPEN


def test_manual_rules() -> None:
    accepted = on_manual(OPEN, Status.RISK_ACCEPTED, ActorKind.USER, "Compensating WAF rule 12")
    assert accepted.state.status is Status.RISK_ACCEPTED
    with pytest.raises(TransitionError, match="Only users"):
        on_manual(OPEN, Status.FALSE_POSITIVE, ActorKind.AI, "model says so")
    with pytest.raises(TransitionError, match="Only users"):
        on_manual(OPEN, Status.MITIGATED, ActorKind.SYSTEM, "automation")
    with pytest.raises(TransitionError, match="cannot be set manually"):
        on_manual(OPEN, Status.RESOLVED, ActorKind.USER, "patched")
    with pytest.raises(TransitionError, match="justification"):
        on_manual(OPEN, Status.FALSE_POSITIVE, ActorKind.USER, "  ")
    resolved = FindingState(Status.RESOLVED, Confidence.CONFIRMED)
    with pytest.raises(TransitionError, match="verification"):
        on_manual(resolved, Status.PENDING_VERIFICATION, ActorKind.USER, "check")
    assert on_manual(OPEN, Status.OPEN, ActorKind.USER, "").changed is False
