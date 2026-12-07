# ADR 0005 · Background job contract

Status: PROPOSED by Agent 02 on 2026-12-07 (ARGUS-025, REV-ARCHITECTURE-002). D2 request DEC-0005 (`.agent/decisions/pending/DEC-0005-job-contract.md`) awaits Agent 03 review. The proposal changes no code yet.

## Context

Celery, RabbitMQ, Redis and Beat currently run a heartbeat and an echo task. The configuration has no time limits, early acknowledgement, the default prefetch, no retry policy, no idempotency and a non-durable `rpc://` result backend. That is acceptable for probes but unsafe for ingestion (ARGUS-004/005), intelligence imports (ARGUS-006) and scan processing (ARGUS-007). Those tasks will run for minutes, touch PostgreSQL state and can be delivered more than once.

## Decision

Tasks are written against an internal contract, not against Celery primitives. Celery stays the transport. The contract keeps a later move to a PostgreSQL-backed queue cheap.

1. **Delivery is at least once.** Use `acks_late=True` and `task_reject_on_worker_lost=True`, and set `worker_prefetch_multiplier=1` for long-running queues. Every task must be safe to run twice.
2. **Idempotency comes from PostgreSQL, not from the broker.** Each job carries a `job_key` derived from its inputs, for example `ingest:{source_instance_id}:{cursor}`. A `job_run` table (migration `0006_*`, claimed with this ADR) records the key, attempt, state, lease expiry and the `collection_run` it produced. The task claims the key with `INSERT ... ON CONFLICT DO NOTHING`, or takes over an expired lease, in its own transaction. Domain writes and the completion mark commit in one transaction. A duplicate delivery of a completed key is a no-op.
3. **Every job has a time budget.** Each task type declares `soft_time_limit` and `time_limit`. The lease is longer than `time_limit`. The defaults for unknown tasks are 60 s and 90 s. Connector tasks checkpoint their cursor only after a durable commit (ADR 0004 rule 6).
4. **Retries are bounded.** Only errors classified as transient retry: network, broker, database serialisation or deadlock, and HTTP 429/5xx. Retries use exponential backoff with jitter (base 10 s, cap 10 min, at most 5 attempts). Permanent errors (validation, authorisation, egress policy denial) fail immediately. Exhausted or permanent failures set the `job_run` state to `failed` with a sanitised error summary. A failed collection run is recorded as `failed`/`unknown` so that it can never resolve findings.
5. **Routing is fixed.** There are three queues: `argus.control` (heartbeats, probes; short limits), `argus.ingest` (connector collection and normalisation) and `argus.analysis` (correlation and scoring). Each task name maps to exactly one queue in code. The queue names make it possible to narrow broker permissions later (DEC-0004).
6. **Results are stored by tasks, not by the broker.** Tasks write their outcome to PostgreSQL. The `rpc://` backend remains for probes only, and no workflow depends on a Celery result.
7. **Payloads are small and non-sensitive.** Use JSON with IDs and cursors only. A payload never carries credentials, tokens, raw evidence or personal data. Tasks load what they need from PostgreSQL inside the job.
8. **Jobs are observable.** Every attempt logs `job_key`, task name, attempt, outcome and duration through `argus.logs`. Manual job actions (re-run, cancel) are audited (ADR 0004 audit trail).
9. **Scheduling stays single-instance.** Beat remains a single process. A scheduled task enqueues by `job_key` per period, for example `{task}:{period_start}`, so a duplicate scheduler or restart does not duplicate work.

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
- Contract helper with tests for duplicate delivery, lease expiry takeover, transient retry exhaustion and permanent failure, all against PostgreSQL with synthetic data.
- Worker configuration (`acks_late`, `reject_on_worker_lost`, prefetch, default limits, routes) with an integration test that kills a worker during a task and observes redelivery without a duplicate effect.
