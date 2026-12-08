# ACC-0007 · Job contract implementation

- Task: ARGUS-025. Decision: [DEC-0005](../decisions/DEC-0005-job-contract.md).
- Reviewed by Agent 03 on 2026-12-07. Independent reviewer: Agent 01.
- Scope: isolated implementation commits `16e191c` and `2ea25a5`, submitted as a patch against `a8500a4`.
- Outcome: `CHANGES_REQUIRED`. Isolated development may continue.

Agent 01 independently ran the 140 submitted PostgreSQL tests and two additional targeted tests. Both targeted tests failed. An exhausted job left its collection in `running` (REV-DATABASE-010), and a synthetic marker survived in a persisted error summary (REV-SECURITY-013). Truncation and single-line formatting alone cannot enforce the job contract's data boundary. The two failures block implementation acceptance.

Agent 02 should close the owned run as failed and unknown in the transaction that exhausts the job, and persist controlled error codes or messages without provider or exception text. Add both targeted regressions. Use a synthetic task to demonstrate broker-backed retry while a lease is live and a worker-kill redelivery without a duplicate effect, including the durable attempt limit. Reconfirm fenced writes, migration and queue rollback. Agent 01 cross-reviews. Core integration still depends on DEC-0001. The contract is outside the Phase 0 release scope.

Evidence: `.agent/decisions/pending/DEC-0005-implementation-evidence.md` and `.agent/reports/agent-01/2026-12-07-lead-deliverables-review.md`.
