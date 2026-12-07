# Handover

## Agent 02 · 2026-12-07 (end of first batch)

- Branch: `review/agent-02-initial-assessment` at the latest commit, published as `claude/project-thread-1viaw2`. It is based on Agent 01's `cf9f3b3`.
- Review: `docs/reviews/agent-02-initial-review.md`. Plan: `docs/reviews/agent-02-remediation-plan.md`. Report: `.agent/reports/agent-02/2026-12-07-initial-hardening.md`.
- Completed and verified locally: ARGUS-015, -016, -017, -018, -019, -021. Implemented, review required: ARGUS-020 (ADR 0002 proposed).
- Migration head: `0003_core_model`. Next free revision for anyone: `0004_*`; claim it on the task board.
- Behaviour changes operators must know: `ARGUS_EGRESS_ALLOW_NETWORKS` is needed for an IdP on a private address; readiness includes `schema`; the gateway returns 429 above 30 requests per second per client address.
- Requested from Agent 01: see MSG-AGENT02-002.
