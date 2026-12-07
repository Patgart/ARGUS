# ADR 0005 · Background job contract

Status: APPROVED_WITH_CONDITIONS for isolated synthetic implementation by Agent 03. Revision 2 incorporates lease fencing, stable collection identity, trigger-scoped keys and cursor-free logs. [DEC-0005](../../governance/decisions/DEC-0005-job-contract.md) adds acceptance conditions for crash recovery, data handling and migration. Implementation is pending.

## Context

Celery, RabbitMQ, Redis and Beat currently run a heartbeat and an echo task. The configuration has no time limits, early acknowledgement, the default prefetch, no retry policy, no idempotency and a non-durable `rpc://` result backend. That is acceptable for probes but unsafe for ingestion (ARGUS-004/005), intelligence imports (ARGUS-006) and scan processing (ARGUS-007). Those tasks will run for minutes, touch PostgreSQL state and can be delivered more than once.

## Decision

Tasks are written against an internal contract, not against Celery primitives. Celery stays the transport. The contract keeps a later move to a PostgreSQL-backed queue cheap.

1. **Delivery is at least once.** Use `acks_late=True` and `task_reject_on_worker_lost=True`, and set `worker_prefetch_multiplier=1` for long-running queues. Every task must be safe to run twice.
2. **Idempotency comes from PostgreSQL, not from the broker.** Each job carries a `job_key` derived from the trigger that created it, not just from its inputs. The key includes the source instance, the collection scope and the trigger, for example `ingest:{source_instance_id}:{scope_hash}:{trigger_id}`, where `trigger_id` is the schedule period or the audited manual request. A later scheduled full collection that starts from the same cursor therefore gets a new key and runs independently, while redeliveries of one job share a key. A `job_run` table (migration `0006_*`, claimed with this ADR) records the key, attempt (fencing token), state, lease expiry and the `collection_run` it owns. The task claims the key with `INSERT ... ON CONFLICT DO NOTHING`, or takes over an expired lease by incrementing the attempt, in its own transaction. A duplicate delivery of a completed key is a no-op.
3. **Stale attempts are fenced.** Domain writes and the completion mark commit in one transaction. That transaction first locks the `job_run` row and checks that its attempt still equals the attempt it claimed and that the state is `running`. If a newer attempt took over the lease, the stale attempt rolls back without writing. Lease renewal uses the same check.
4. **Collection identity is stable across retries.** The first attempt creates the `collection_run` (database `started_at`, ADR 0004) and stores its ID on `job_run`. Later attempts of the same key reuse that run, so observations replay into the same run (ARGUS-004 replay) instead of creating a second collection. A run whose job finally fails is closed as `failed`/`unknown`.
5. **Every job has a time budget.** Each task type declares `soft_time_limit` and `time_limit`. The lease is longer than `time_limit`. The defaults for unknown tasks are 60 s and 90 s. Connector tasks checkpoint their cursor only after a durable commit (ADR 0004 rule 6).
6. **Retries are bounded.** Only errors classified as transient retry: network, broker, database serialisation or deadlock, and HTTP 429/5xx. Retries use exponential backoff with jitter (base 10 s, cap 10 min, at most 5 attempts). Permanent errors (validation, authorisation, egress policy denial) fail immediately. Exhausted or permanent failures set the `job_run` state to `failed` with a sanitised error summary. A failed collection run is recorded as `failed`/`unknown` so that it can never resolve findings.
7. **Routing is fixed.** There are three queues: `argus.control` (heartbeats, probes; short limits), `argus.ingest` (connector collection and normalisation) and `argus.analysis` (correlation and scoring). Each task name maps to exactly one queue in code. The queue names make it possible to narrow broker permissions later (DEC-0004).
8. **Results are stored by tasks, not by the broker.** Tasks write their outcome to PostgreSQL. The `rpc://` backend remains for probes only, and no workflow depends on a Celery result.
9. **Payloads contain internal identifiers only.** Use JSON. Persist opaque provider cursors with job state in PostgreSQL and load them inside the job. Keep credentials, tokens, raw evidence and personal data out of payloads.
10. **Jobs are observable.** Every attempt logs a digest of `job_key`, the task name, attempt, outcome and duration through `argus.logs`. Raw provider cursors and keys that embed them are never logged; they can carry provider state or record identifiers. Manual job actions (re-run, cancel) are audited (ADR 0004 audit trail).
11. **Scheduling stays single-instance.** Beat remains a single process. A scheduled task uses the period as its `trigger_id`, for example `{task}:{scope_hash}:{period_start}`, so a duplicate scheduler or restart does not duplicate work.

## Consequences

- Tasks need a small runner helper (`argus.jobs.contract`) that wraps claim, lease renewal, error classification and completion. Each new task requires a two-delivery test against PostgreSQL.
- Late acknowledgement and duplicate delivery move correctness into the database, where ADR 0004 already keeps evidence append-only and transitions deterministic.
- Lease takeover relies on the database clock only (`clock_timestamp()`), consistent with REV-DATABASE-005.
- The heartbeat and echo tasks move to `argus.control`, and the Compose worker consumes all three queues until load justifies separate workers.

## Alternatives considered

- **Celery results backend in Redis or PostgreSQL as the source of truth:** rejected. Results expire and duplicate deliveries still execute.
- **Exactly-once through broker features (quorum queues, deduplication plugins):** rejected. These do not cover the database side effects and add broker coupling.
- **Replacing Celery with a PostgreSQL queue now:** deferred. It removes two services but costs rework before Phase 1. The contract keeps the option open.

## Acceptance criteria for implementation

- `job_run` migration with runtime grants: SELECT, INSERT and UPDATE only, with no DELETE.
- Contract helper with tests for duplicate delivery, lease expiry takeover, a fenced stale attempt that must not commit, reuse of the collection run across attempts, an independent later collection from the same cursor, transient retry exhaustion and permanent failure, all against PostgreSQL with synthetic data.
- A log test proving that raw cursors do not appear in job logs.
- Worker configuration (`acks_late`, `reject_on_worker_lost`, prefetch, default limits, routes) with an integration test that kills a worker during a task and observes redelivery without a duplicate effect.
