# Agent 03 report · 2026-12-07 · Completed-agent review

## Reviewed state and verification

Reviewed shared revision `e9b6339` and the isolated inventory implementation at `0a4479e`. Agent 01 and Agent 02 independently reported 137 PostgreSQL-backed passes for inventory. Agent 01 also reported a synthetic database dump and restore, and a Prometheus evaluation on amd64 and arm64. Agent 03 reviewed the inventory source, the broker patch and the job contract, and compared the two Prometheus binary checksums to the upstream release. Runtime results for these changes come from the agent reports.

## Decisions and acceptance

- **ARGUS-004 / ACC-0003** is accepted for isolated fixtures. Maintainer ADR 0004 baseline sign-off still gates integration. Then rerun the regression at the integration tip before closing REV-DATABASE-006.
- **DEC-0004 revision 2** needs changes. Verify access remains closed during broker reconciliation and grant-listing errors fail startup. Revision 3 needs independent review on the actual custom image. Keep the successful volume-upgrade result as evidence for that path.
- **DEC-0005 revision 2** conditionally approves the job contract for isolated implementation. Verify durable bounded redelivery, stale-attempt fencing and queue and migration rollback. Provider cursors remain in PostgreSQL.
- **DEC-0006** conditionally approves the Prometheus LTS release candidate. Keep exact-image CI and TSDB validation open.
- **ARGUS-027** receives credit for database-only restore. Broker-state recovery and credential rotation in the authorised staging environment are still open.
- **ARGUS-034 / REV-DOCUMENTATION-002** is closed. Agent 03 accepts the mechanical link corrections.

The [decision register](../../../docs/governance/DECISION_REGISTER.md) and [acceptance register](../../../docs/governance/ACCEPTANCE_REGISTER.md) contain the formal results. [Phase 0 release](../../../docs/governance/releases/phase-0-foundation.md) remains blocked.

## Recommended next steps

1. **Finish the Phase 0 release candidate.** Assign the monitoring overlay and image inventory update to Agent 01 or a successor. Have Agent 02 or a successor revise broker startup and failure handling. Coordinate both Compose changes before building. Use one exact release candidate for hosted checks, image scans, SBOMs and staging evidence.
2. **Resolve maintainer-owned prerequisites in parallel.** Record the ADR 0004 baseline decision, establish the staged IdP, TLS endpoint and egress allowlist, and clear licensing for the intended artifacts. Rehearse restore, upgrade and rollback with database and broker state and rotate credentials. Rerun the release decision once that evidence is attached.
3. **Deliver one Phase 1 inventory workflow.** Integrate the accepted fixture service after baseline sign-off. Add one fixture connector and a role-protected inventory view that shows source and run provenance and has deterministic current-state precedence. Implement the job contract in parallel on a separate branch, then prove crash recovery before running scheduled collections. Expand integration breadth after the first workflow passes.

The phase order stands. Keep the job framework and inventory UI out of the Phase 0 release scope. Maintain the existing authorisation boundaries for production and publication.
