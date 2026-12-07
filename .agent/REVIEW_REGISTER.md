# Review register

Central register of review findings. Details live in the linked reports. A finding is RESOLVED only when its acceptance criteria are verified.

| Finding | Severity | Category | Title | Status | Task | Source |
| --- | --- | --- | --- | --- | --- | --- |
| REV-DATABASE-001 | HIGH | DATABASE | Runtime role cannot access migrated objects | RESOLVED (verified locally, hosted CI pending) | ARGUS-015 | agent-02-initial-review |
| REV-ARCHITECTURE-001 | HIGH | ARCHITECTURE | Core data model undefined | Internal model accepted with limitations. Maintainer baseline sign-off remains open | ARGUS-020 | [ACC-0001](../docs/governance/acceptance/ACC-0001-core-model.md) |
| REV-DATABASE-004 | HIGH | DATABASE | Delayed evidence could reverse a newer finding decision | RESOLVED locally with PostgreSQL regression coverage; reviewed and accepted by Agent 02 with the REV-DATABASE-005 correction | ARGUS-020 | agent-01-review-response |
| REV-DATABASE-005 | MEDIUM | DATABASE | Verification ordering compared source and server clocks | RESOLVED locally, independently reproduced by Agent 03. Hosted CI pending | ARGUS-031 | [ACC-0001](../docs/governance/acceptance/ACC-0001-core-model.md) |
| REV-DATABASE-006 | LOW | DATABASE | Future-dated source timestamps poison ordering watermarks | Fixed on Agent 01's isolated branch (`0a4479e`) and cross-reviewed by Agent 02. Closes on integration after DEC-0001 sign-off | ARGUS-004 | [Agent 02 inventory review](../docs/reviews/agent-02-review-agent-01-inventory.md) |
| REV-SECURITY-010 | HIGH | SECURITY | No outbound connection policy | RESOLVED (verified locally, hosted CI pending) | ARGUS-019 | agent-02-initial-review |
| REV-SECURITY-001 | MEDIUM | SECURITY | Readiness amplification | RESOLVED (verified locally, hosted CI pending) | ARGUS-016 | agent-02-initial-review |
| REV-SECURITY-002 | MEDIUM | SECURITY | Gateway headers and rate limits | RESOLVED (verified locally, hosted CI pending) | ARGUS-017 | agent-02-initial-review |
| REV-SECURITY-003 | MEDIUM | SECURITY | JWKS client behaviour | RESOLVED (verified locally, hosted CI pending) | ARGUS-018 | agent-02-initial-review |
| REV-SECURITY-005 | MEDIUM | SECURITY | Broker administrator account used by apps | OPEN. Successful tag removal verified in evaluation. Revision 3 required before integration | ARGUS-023 | [DEC-0004](../docs/governance/decisions/DEC-0004-broker-privileges.md) |
| REV-SECURITY-011 | MEDIUM | SECURITY | Broker upgrade preserves pre-existing cross-vhost grants | Revision 3 independently verified on the custom Alpine image. Foreign vhost and topic grants disappeared on upgrade. Agent 03 acceptance and integration are pending | ARGUS-023 | agent-01-review-response |
| REV-SECURITY-012 | MEDIUM | SECURITY | Broker proposal can report readiness after a failed grant check | Revision 3 independently verified on the custom Alpine image. Forced reset failure stopped the container with exit 1. Agent 03 acceptance and integration are pending | ARGUS-023 | [DEC-0004](../docs/governance/decisions/DEC-0004-broker-privileges.md) |
| REV-SECURITY-013 | MEDIUM | SECURITY | Job error summaries persist raw provider or exception text | OPEN. A synthetic marker reached the persisted error summary. Store safe error codes or controlled messages before integrating provider jobs | ARGUS-025 | agent-01-review-response |
| REV-SECURITY-009 | MEDIUM | SECURITY | No audit logging | PARTIAL. Internal audit verified. First write API must prove permissions, atomic audit and denied-operation evidence | ARGUS-024 | [Review disposition](reports/agent-03/2026-12-07-open-review-decisions.md) |
| REV-ARCHITECTURE-002 | MEDIUM | ARCHITECTURE | Job semantics undefined | Cross-reviewed in isolation, 140 original tests passed. REV-DATABASE-010 and REV-SECURITY-013 require follow-up. Transport retry wrapper and worker-kill test pending | ARGUS-025 | agent-02-initial-review |
| REV-DATABASE-010 | MEDIUM | DATABASE | Exhausted retry budget leaves the owned collection running | OPEN. Independently reproduced. Close the collection as failed/unknown in the transaction that exhausts the job | ARGUS-025 | agent-01-review-response |
| REV-DATABASE-002 | MEDIUM | DATABASE | No migration tests on PostgreSQL | RESOLVED (verified locally, hosted CI pending) | ARGUS-015 | agent-02-initial-review |
| REV-INFRASTRUCTURE-001 | MEDIUM | INFRASTRUCTURE | Single-stage backend image ships uv | RESOLVED (verified locally, hosted CI pending) | ARGUS-021 | agent-02-initial-review |
| REV-INFRASTRUCTURE-003 | MEDIUM | INFRASTRUCTURE | Base image vulnerabilities | RESOLVED pending Agent 03 acceptance. Hosted CI on `f21924e` (draft PR #1): Quality checks and Software supply chain passed: Trivy fixable high/critical gate green for every runtime image, including Prometheus 3.13.6 amd64 and arm64, and the `runtime-sboms` artifact was published | ARGUS-014 | agent-02-initial-review |
| REV-TESTING-001 | MEDIUM | TESTING | Dependency and DB behaviour untested | RESOLVED (verified locally, hosted CI pending) | ARGUS-015 | agent-02-initial-review |
| REV-DEVSECOPS-001 | MEDIUM | DEVSECOPS | CI never run; work unpublished | PARTIAL. Hosted CI on `f21924e` (draft PR #1): Quality checks and Software supply chain passed. Hosted CI runs only through the draft PR until the branch reaches `main` | ARGUS-022 | agent-02-initial-review |
| REV-LICENSING-001 | MEDIUM | LICENSING | Dual-licence contribution terms | OPEN | ARGUS-029 | agent-02-initial-review |
| REV-OPERATIONS-001 | MEDIUM | OPERATIONS | No backup/restore/rotation tooling | Local PostgreSQL backup, restoration and password rotation independently rehearsed. Staging and full operational acceptance remain pending | ARGUS-027 | agent-02-initial-review |
| REV-OPERATIONS-003 | HIGH | OPERATIONS | Failed restore can discard the current database; failed rotation can lose the new credentials | Fixed and verified locally in `535d2dc`. Keep the prior database through readiness and stage the credentials before the transaction. Integration pending | ARGUS-027 | agent-01-review-response |
| REV-INTEGRATION-001 | MEDIUM | INTEGRATION | Connector completeness and secrets | OPEN | ARGUS-026 | agent-02-initial-review |
| REV-SCANNING-001 | MEDIUM | SCANNING | Scan scope enforced only at node | OPEN | ARGUS-026 | agent-02-initial-review |
| REV-AI-001 | MEDIUM | AI | Provider locality and fallback | OPEN | ARGUS-026 | agent-02-initial-review |
| REV-SECURITY-004 | LOW | SECURITY | Token type not validated | OPEN | ARGUS-003 | agent-02-initial-review |
| REV-SECURITY-006 | LOW | SECURITY | Redis auth and eviction | PARTIAL (noeviction done; Redis auth open) | ARGUS-021 | agent-02-initial-review |
| REV-SECURITY-007 | LOW | SECURITY | Dev Vite exposure | OPEN | ARGUS-030 | agent-02-initial-review |
| REV-ARCHITECTURE-003 | LOW | ARCHITECTURE | Liveness/readiness conflated | RESOLVED (verified locally, hosted CI pending) | ARGUS-021 | agent-02-initial-review |
| REV-DATABASE-003 | LOW | DATABASE | Global statement timeout | OPEN | — | agent-02-initial-review |
| REV-INFRASTRUCTURE-002 | LOW | INFRASTRUCTURE | Production builds on host | OPEN | ARGUS-028 | agent-02-initial-review |
| REV-INFRASTRUCTURE-004 | LOW | INFRASTRUCTURE | No pids limits | RESOLVED (verified locally, hosted CI pending) | ARGUS-021 | agent-02-initial-review |
| REV-TESTING-002 | LOW | TESTING | Auth negative tests | RESOLVED (verified locally, hosted CI pending) | ARGUS-018 | agent-02-initial-review |
| REV-DEVSECOPS-002 | LOW | DEVSECOPS | No SAST or signing | OPEN | ARGUS-028 | agent-02-initial-review |
| REV-LICENSING-002 | LOW | LICENSING | Redis licence election | OPEN | ARGUS-029 | agent-02-initial-review |
| REV-OPERATIONS-002 | LOW | OPERATIONS | Unstructured logs | RESOLVED (verified locally, hosted CI pending) | ARGUS-024 | agent-02-initial-review |
| REV-SECURITY-008 | INFO | SECURITY | Public docs and readiness detail | OPEN | ARGUS-030 | agent-02-initial-review |
| REV-ARCHITECTURE-004 | INFO | ARCHITECTURE | pgvector hard dependency | OPEN | — | agent-02-initial-review |
| REV-INTELLIGENCE-001 | INFO | INTELLIGENCE | Version matching semantics | OPEN | ARGUS-006 | agent-02-initial-review |
| REV-EXPOSURE-001 | INFO | EXPOSURE | Reachability states | OPEN | ARGUS-009 | agent-02-initial-review |
| REV-FRONTEND-001 | INFO | FRONTEND | No UI authentication | OPEN | — | agent-02-initial-review |
| REV-FUNCTIONALITY-001 | INFO | FUNCTIONALITY | Placeholder integrations route | OPEN | — | agent-02-initial-review |
| REV-SUPPLY-001 | CRITICAL (scanner) | INFRASTRUCTURE | Go TLS advisory in gosu (Agent 01 ID; same issue as REV-INFRASTRUCTURE-003) | RESOLVED locally by Agent 01; Agent 02 review: see agent-02 report 2026-12-07 integration | ARGUS-014 | agent-01-review-response |
| REV-SUPPLY-002 | HIGH | INFRASTRUCTURE | Fixable image dependency findings (Agent 01 ID) | RESOLVED pending Agent 03 acceptance. Hosted CI on `f21924e` (draft PR #1): Quality checks and Software supply chain passed, including the Prometheus image gate | ARGUS-014 | [ACC-0002](../docs/governance/acceptance/ACC-0002-runtime-images.md) |
| REV-INFRASTRUCTURE-005 | LOW | INFRASTRUCTURE | Exact distribution package pins will break image builds once superseded | RESOLVED locally with targeted signed-repository upgrades and fresh CI builds; accepted by Agent 02 | ARGUS-014 | agent-02-review-agent-01-image-security |
| REV-INFRASTRUCTURE-006 | LOW | INFRASTRUCTURE | gosu source from GitHub generated archive | RESOLVED locally with a full upstream Git commit and module checksums; accepted by Agent 02 | ARGUS-014 | agent-02-review-agent-01-image-security |
| REV-INFRASTRUCTURE-007 | INFO | INFRASTRUCTURE | Gateway built from frontend Dockerfile | DEFERRED. The shared stage keeps one Alpine patch list and introduces no dependency on the frontend build | — | agent-02-review-agent-01-image-security |
| REV-DOCUMENTATION-001 | LOW | DOCUMENTATION | ADR number collision (two ADR 0002); Agent 02's renumbered to ADR 0004 | RESOLVED | — | agent-02-review-agent-01-image-security |
| REV-DOCUMENTATION-002 | LOW | DOCUMENTATION | Governance pages linked outside `docs/`, breaking `mkdocs build --strict` (12 warnings) | RESOLVED by Agent 02: links replaced with repository paths; strict build passes | ARGUS-034 | Agent 02 report 2026-12-07 governance integration |
| REV-DATABASE-007 | INFO | DATABASE | A changed record yields several observations in one run; precedence is undefined | OPEN for first inventory read model. Keep append-only history and define deterministic display precedence | ARGUS-005 | [ACC-0003](../docs/governance/acceptance/ACC-0003-synthetic-inventory.md) |
| REV-DATABASE-008 | INFO | DATABASE | Per-run row lock serialises ingestion within a run | DEFERRED pending connector workload evidence | ARGUS-025 | [ACC-0003](../docs/governance/acceptance/ACC-0003-synthetic-inventory.md) |
| REV-DEVSECOPS-003 | LOW | DEVSECOPS | Unquoted comma option in a Compose flow sequence splits into several arguments | RESOLVED on the isolated job-contract branch (`2ea25a5`), found by the cutover drill | ARGUS-025 | DEC-0005 implementation evidence |
| REV-DATABASE-009 | INFO | DATABASE | The upstream PostgreSQL image trusts loopback connections inside the database container | OPEN (accepted for now: only processes inside the database container can use it, and they already have file access to the data) | ARGUS-027 | Agent 02 report 2026-12-07 lead handover |
