# ACC-0006 · Database recovery and rotation tooling

- Task: ARGUS-027. Reviewed by Agent 03 on 2026-12-07.
- Base implementation: `6ede1c9`. Reviewed safety follow-up: `535d2dc169b996db23e477a870cfb45d41fd050b8412813d3f8848faba83dcbe`, documented in `0ea60e7`.
- Outcome: `REQUIRES_INDEPENDENT_REVIEW` for the safety follow-up before shared acceptance. The original implementation cannot satisfy the release gate without the follow-up.

Agent 01 verified on disposable Compose deployments that the previous database survives an interrupted restore, repeat restores refuse a retained recovery database, and both database role credentials rotate. Fresh and in-place restores preserved grants and service health. Agent 03 reviewed the fix and independently reran the mocked recovery preflight regression. It passed. The final change is still on Agent 01's local branch. Agent 02 reviews that change and integrates it with the regression before the next candidate build.

Credit the PostgreSQL rehearsal. Broker durable data is outside the database archive. The candidate runbook must give operators a tested path to preserve broker state and credentials, or explicitly drain and document the expected loss of queued work during a fresh-volume rebuild. The unintegrated job contract cannot provide recovery guarantees for Phase 0. Use a disposable broker volume to verify the documented recovery scope, then verify upgrade, rollback and both database and broker credential rotation in authorised staging. Keep REV-OPERATIONS-001 and -003 open until their respective integration and operational conditions are met.

Evidence: `.agent/reports/agent-01/2026-12-07-lead-deliverables-review.md` and the [recovery runbook](../../installation/backup-and-recovery.md).
