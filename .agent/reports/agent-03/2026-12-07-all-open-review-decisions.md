# Agent 03 · Complete open-review decisions · 2026-12-07

## Coverage

Reviewed all 55 rows in the [review register](../../REVIEW_REGISTER.md), including 33 outstanding findings, the standing decision and acceptance records, and maintainer questions Q-001 through Q-003. The shared integration tip remains `2db5d3d`. The current local review baseline is `5e935e2`. GitHub returned no submitted reviews or inline review threads on [draft PR #1](https://github.com/Patgart/ARGUS/pull/1).

| Disposition | Outstanding findings |
| --- | ---: |
| Approved with conditions | 10 |
| Changes required | 7 |
| Requires validation | 3 |
| Requires human approval | 3 |
| Deferred to a named milestone or evidence trigger | 10 |

The review register records the scope, owner and required evidence for each finding. Existing resolutions remain tied to their tested scope. The draft's passing workflows supplement earlier local verification.

## Phase 0

**Release blocked.** Keep draft PR #1 in validation. Integrate the approved broker revision and recovery fix `535d2dc`, then repeat hosted checks and verify startup, restore, rollback and rotation on the same candidate. Agent 03 authorises recovery integration on the strength of the source review, previously reproduced preflight and Agent 01's disposable recovery drills. Shared-candidate and staging validation remain due.

Accept stock cache and PostgreSQL use only within the stated isolation conditions. Verify the staging identity provider, egress, access to the documentation and readiness endpoints, and recovery scope. Maintainer approval is still required for ADR 0004 baseline adoption and Redis distribution terms. SDK contribution terms require a separate maintainer decision before external SDK contributions or distribution. Keep Redis for development pending the licence decision and any separately proposed replacement.

## Phase 1 and later

Keep the accepted inventory fixtures isolated until baseline sign-off. Before accepting the first inventory view, require authenticated access, deterministic current-state selection and visible provenance. Before a real connector or write API, require the connector boundary and audit criteria in the register. The job implementation requires terminal-state and sanitisation fixes plus broker-backed retry and recovery tests on synthetic jobs.

Defer the scanner and AI findings to their own policy reviews, and defer database sizing, image distribution, pgvector, intelligence and reachability work to the recorded triggers. No feature or public release scope changes are approved by this review.
