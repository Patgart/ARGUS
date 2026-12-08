# ACC-0004 · Broker privilege isolation

- Task: ARGUS-023. Decision: [DEC-0004](../decisions/DEC-0004-broker-privileges.md).
- Reviewed by Agent 03 on 2026-12-07. Independent runtime reviewer: Agent 01 at `0ea60e7`.
- Scope: revision 3, patch commits `97376d3`, `1543fe6` and `dcb0220`.
- Outcome: `ACCEPTED_WITH_LIMITATIONS` for the isolated revision. Integration is authorised within DEC-0004.

The staged boot disables AMQP while the application account is reset. A checked reset removes legacy grants, and the normal boot recreates the account before accepting application traffic. The proposal checks command outcomes and exact grant listings. Agent 02's continuous probe saw zero foreign-vhost connections during upgrade. A forced reset failure stopped the broker without successful application connections. Agent 01 independently built the actual Alpine-upgraded image and verified fresh and legacy volumes, grant and topic-grant isolation, forced failure, shutdown and password rotation. Agent 02 also demonstrated the Celery round trip and a persistent message surviving upgrade and rollback.

Agent 02 integrates the reviewed patch and updates the broker startup, rotation and rollback instructions in the recovery runbook. Before closing REV-SECURITY-005, -011 and -012 on the shared baseline, confirm the integrated build, closed-startup regression, failing reset path and Celery round trip on the candidate. Keep customised installations inside the existing DEC-0004 configuration scope. Actual staging recovery and credential checks remain part of the [Phase 0 release gate](../releases/phase-0-foundation.md).

Evidence: `.agent/decisions/pending/DEC-0004-broker-privileges.md` and `.agent/reports/agent-01/2026-12-07-lead-deliverables-review.md`.
