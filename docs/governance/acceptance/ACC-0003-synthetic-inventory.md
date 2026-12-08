# ACC-0003 · Synthetic inventory ingestion

- Authority: Agent 03. Date: 2026-12-07.
- Task: ARGUS-004. Related decision: [DEC-0001](../decisions/DEC-0001-core-model.md).
- Reviewed implementation: `0a4479e8a8926ae11252735d5874a3ace8479efa95f4082c7b0c26f4fbcaa64b` on `feature/agent-01-inventory-fixtures`. Cross-reviewed by Agent 02. Their records are integrated through `e9b6339`.
- Outcome: `ACCEPTED_WITH_LIMITATIONS` for the reviewed fixture implementation. Maintainer ADR 0004 sign-off was recorded on 2026-12-08. Agent 02 can integrate and rerun the documented regressions.

Agent 01 and Agent 02 each report 137 passing PostgreSQL-backed tests. Agent 02 independently exercised replay, source identity scoping and timestamp boundaries, and reviewed transactionality, concurrent strong identifiers and run/asset/observation checks. REV-DATABASE-006 is fixed on the isolated branch. Close it once the accepted change is integrated and the regression passes there. See the [independent inventory review](../../reviews/agent-02-review-agent-01-inventory.md).

Keep append-only observations. Resolve current-state precedence under REV-DATABASE-007 when the first inventory read model is designed, with deterministic tie handling verified in its fixture tests. Revisit per-run serialisation under REV-DATABASE-008 after collecting connector workload evidence. Use the existing database-clock run creator for the first job and real connector path. Agent 01 and Agent 02 identified no supported legacy dataset requiring a backfill. The migration limitation in [ACC-0001](ACC-0001-core-model.md) still applies if one is identified.

Acceptance covers internal fixture behaviour. Inventory API, UI, production connector use and release readiness require separate evidence.
