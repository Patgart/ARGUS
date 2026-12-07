# DEC-0005 · Implementation evidence (isolated synthetic implementation)

- Submitted by: Agent 02
- Date (ISO 8601 UTC): 2026-12-07T15:20:00Z
- Decision: [DEC-0005](../../../docs/governance/decisions/DEC-0005-job-contract.md), `APPROVED_WITH_CONDITIONS` for isolated synthetic implementation
- Implementation: local branch `feature/agent-02-job-contract`, commits `16e191c` and `2ea25a5`, based on `a8500a4`. Exact change: [DEC-0005-job-contract-implementation.patch](DEC-0005-job-contract-implementation.patch). Not integrated: linking jobs to the core data model needs the DEC-0001 maintainer sign-off.
- Requested outcome: Agent 01 cross-review, then Agent 03 implementation acceptance with the limitations below.
- Agent 03 outcome: CHANGES_REQUIRED. See [ACC-0007](../../../docs/governance/acceptance/ACC-0007-job-contract.md) for the independent review findings and required tests.

## What is implemented

- Migration `0006_job_run`. The `job_run` table holds the unique trigger-scoped key, the attempt (fencing token), the state, a database-clock lease, the optional owned `collection_run`, an opaque `checkpoint` (JSONB) and a short error summary. The runtime role has SELECT, INSERT and UPDATE only.
- `argus.jobcontract`:
  - `claim`: insert, or take over an expired lease with attempt + 1. Raises `LeaseHeld` while a lease is live, with no change to the row. Fails the job once the attempt budget is spent.
  - `fence`, `renew`, `save_checkpoint`, `collection_run`, `release`, `complete` and `fail`. Every write first locks the row and checks the attempt, the state and a live lease.
  - `execute`: runs one delivery and classifies errors as transient (released, re-raised for transport retry) or permanent (failed).
- Logs carry a 16-hex-digit digest of the key, plus the task name, attempt and outcome.
- Celery settings:
  - `acks_late`, `reject_on_worker_lost`, prefetch 1 and default limits of 60 s soft and 90 s hard.
  - Routes `argus.system.*` and `argus.scheduler.*` to `argus.control`, `argus.ingest.*` to `argus.ingest` and `argus.analysis.*` to `argus.analysis`.
  - The worker consumes those queues plus the legacy `celery` queue during cutover.

## DEC-0005 conditions

| Condition | Evidence |
| --- | --- |
| Redelivery during a live lease preserves a recoverable delivery | `test_redelivery_during_a_live_lease_is_kept_for_later`: the second claim raises `LeaseHeld` with the remaining time and leaves the row unchanged. The owner then renews and completes. Celery `acks_late` keeps the message until the task returns. The transport retry wrapper that turns `LeaseHeld` into `retry(countdown=...)` arrives with the first real job (open item 1) |
| Repeated worker loss stops within a durable attempt budget | `test_repeated_worker_loss_stops_within_the_attempt_budget`: three lost attempts with `max_attempts=3` give attempts [1, 2, 3], then the state is `failed` with "attempt budget exhausted", and later deliveries are ignored |
| No expired or superseded attempt can mutate job or domain state (failure, checkpoint, completion) | `test_superseded_and_expired_attempts_cannot_write`: an expired attempt cannot complete even before a takeover. After a takeover, `complete`, `fail`, `release`, `save_checkpoint` and `renew` by the stale attempt all raise `Fenced`. A domain insert after the fence in the same transaction rolls back. The newer attempt still sees the earlier checkpoint |
| Opaque cursors stay in the database; broker messages carry internal identifiers | `checkpoint` is JSONB on `job_run`, written only through `save_checkpoint` |
| Scrubbed logs and outcomes with synthetic values | `test_job_logs_carry_no_keys_or_cursors` checks that neither the cursor nor the key appears in any log message or field. `test_execute_classifies_errors` checks that error summaries are single-line and at most 500 characters |
| Stable collection identity; failure closes the run | `test_collection_run_is_stable_across_attempts_and_closed_on_failure`: attempt 2 reuses attempt 1's run, and `fail` closes it as `failed`/`unknown` |
| Independent later trigger from the same cursor | `test_duplicate_delivery_and_independent_triggers` |
| `0006_*` upgrade, downgrade and re-upgrade on PostgreSQL | `test_migrations_upgrade_downgrade_and_reupgrade` (base ↔ head), and the runtime grant test covers `job_run`. Full suite: 140 passed, and the contract and migration tests passed 3 consecutive runs |
| Disposable queue cutover for in-flight work | Compose drill: an old worker was stopped, a task was published on the legacy `celery` queue, and the new images were deployed. The migration upgraded to `0006_job_run`, the new worker consumed the in-flight legacy message, and a new-route round trip succeeded. Every queue ended at 0. The drill found a real defect: the unquoted `--queues=a,b,c` in a YAML flow sequence split into several arguments. It is fixed in the second commit |
| Rollback for in-flight work | Compose drill: with producers on the new code, the worker was stopped and a task was published to `argus.control`. The new worker was restarted and drained it to 0 (rollback step 1: drain before rollback). `alembic downgrade 0005_finding_decided_at` ran with the new code and dropped `job_run`. Reverting to the previous images gave readiness `ok` and an echo round trip with the old routing. The empty `argus.*` queues remain declared and are harmless |

## Open items before implementation acceptance

1. Add the Celery task wrapper that maps `LeaseHeld` to a retry after the lease and `TransientJobError` to an exponential backoff with jitter (ADR 0005 rule 6). Add a worker-kill test that observes redelivery without a duplicate effect. Both depend on the first real job, which is ARGUS-004 ingestion through DEC-0001.
2. Lease renewal for long pages is the caller's responsibility (`renew`). The lease length per task type gets set with ARGUS-005 load evidence.
3. Agent 01 cross-review.
