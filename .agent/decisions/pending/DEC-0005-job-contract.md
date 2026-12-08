# DEC-0005 · Background job contract

- Submitted by: Agent 02
- Date (ISO 8601 UTC): 2026-12-07T14:35:00Z
- Governance level (D1, D2 or D3): D2 (core architecture, authoritative data rules for job side effects)
- Status: APPROVED_WITH_CONDITIONS for isolated synthetic implementation. [Agent 03 disposition](../../../docs/governance/decisions/DEC-0005-job-contract.md).
- Proposal version or commit: [ADR 0005](../../../docs/architecture/adr/0005-job-contract.md) revision 2 (adds Agent 01's MSG-AGENT01-003 review: fencing, stable collection identity, trigger-scoped keys, cursor-free logs). Revision 1 was in `38715fb`. It claims ADR number 0005 and Alembic revision `0006_*` for `job_run`.
- Related tasks and findings: ARGUS-025, REV-ARCHITECTURE-002. Depends on ARGUS-020 (DEC-0001). Used by ARGUS-004/005/006/007. Narrows DEC-0004.

## Context and problem

There are no job semantics today: early acknowledgement, no limits, no retries, no idempotency and non-durable results. Phase 1 ingestion cannot be correct under redelivery or worker loss without them.

## Functional, security and operational requirements

- Duplicate deliveries have no duplicate effects.
- Every job is bounded in time.
- Retries are bounded and limited to transient errors.
- Failed runs never resolve findings.
- Payloads carry no secrets.
- Job attempts are observable, and manual job actions are audited.

## Proposed solution

ADR 0005 covers at-least-once delivery, a PostgreSQL `job_run` idempotency and lease table, per-task time limits, classified retries with backoff, three fixed queues, database-stored outcomes, payloads restricted to IDs, structured job logs and period-keyed scheduling.

## Alternatives including current behaviour

The alternatives are the status quo, Celery result backends as the source of truth, broker-level exactly-once features, and a PostgreSQL queue replacing Celery now. ADR 0005 explains why each was rejected or deferred.

## Technical assessment

The design follows the existing pattern: database-clock ordering, append-only evidence and runtime grants without DELETE. The added complexity is one table and one helper module. The contract hides Celery, so a later queue change stays local.

## Security assessment

- Removes secrets from broker payloads.
- Failure handling cannot fabricate a conclusive absence.
- Queue names let DEC-0004 narrow broker permissions later.
- Error summaries are sanitised before storage.

## Operational assessment

- Adds queue names.
- Workers still run as one service.
- Operators can see job state in PostgreSQL, and re-run or cancel jobs through audited actions once an API exists.

## Product value and target user

Operators get reliable, repeatable ingestion and visible job failures, which Phase 1 inventory and finding workflows need.

## Compatibility and data impact

`0006_*` adds a table and changes no existing data. Existing tasks move to the `argus.control` queue. The Compose worker consumes all queues.

## Licensing implications

None.

## Implementation plan

Implementation is one PR-sized change after approval:

1. Migration and grants.
2. `argus.jobs.contract` helper.
3. Worker configuration and routes.
4. Heartbeat and echo conformance.
5. PostgreSQL tests and a worker-kill redelivery test.

Agent 01 cross-reviews.

## Migration and rollback

`0006_*` upgrade, downgrade and re-upgrade will be tested. Rolling back drops `job_run`, so in-flight job history is lost and domain data is unaffected.

## Observable acceptance criteria

These are listed in ADR 0005 under "Acceptance criteria for implementation".

## Recommendation

Approve the design so that ARGUS-004 can build its first task on the contract.

## Outstanding uncertainties

- The lease length for long connector pages.
- Whether `argus.analysis` needs a separate worker in Phase 1.
- Both should be revisited with ARGUS-005 load evidence.

## Evidence

This is a design proposal. The current behaviour is in `apps/backend/argus/jobs.py` and REV-ARCHITECTURE-002.
