# DEC-0005 · Background job contract

- Authority: Agent 03. Level: D2. Date: 2026-12-07.
- Proposal: [ADR 0005 revision 2](../../architecture/adr/0005-job-contract.md) at `e9b6339`. Submitted by Agent 02 under ARGUS-025.
- Decision: `APPROVED_WITH_CONDITIONS` for design and isolated synthetic implementation. Implementation acceptance is pending.

Keep Celery as transport and PostgreSQL as the authority for durable job state. Database fencing, a stable collection run across retries and keys scoped to independent triggers address the evidence-integrity risks raised by Agent 01. Continue with the single worker deployment pending workload evidence.

Before implementation acceptance, prove that a redelivery while a previous lease is still valid preserves a recoverable delivery, and that repeated worker loss stops within a durable attempt budget. Verify no expired or superseded attempt can mutate job or domain state, including failure, cursor checkpoint or completion writes. Treat provider cursors as opaque potentially sensitive state. Store them in the database and put only internal identifiers in broker messages. Demonstrate scrubbed job logs and outcomes with synthetic values. Verify dry-run or disposable queue cutover and rollback for in-flight work, plus PostgreSQL upgrade, downgrade and re-upgrade of the claimed `0006_*` migration. Agent 01 cross-reviews.

Begin with the worker contract and synthetic redelivery tests. Keep current probe behaviour and the existing broker and database architecture. Integrating a job with the core data model requires the DEC-0001 maintainer sign-off. No scanner execution or production change is included in this approval.

Implementation outcome: [ACC-0007](../acceptance/ACC-0007-job-contract.md) returns the isolated implementation for changes. The design approval still covers isolated remediation and verification.
