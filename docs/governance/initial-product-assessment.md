# Initial ARGUS product assessment

## 1. Executive summary

ARGUS has a working Phase 0 foundation. An operator can view platform health, and developers can run migrations and exercise the job plane. The project still needs a verified release candidate and its first complete inventory workflow. Prioritise a reproducible staging deployment and a synthetic asset-to-inventory workflow. The [Phase 0 release assessment](releases/phase-0-foundation.md) is blocked.

## 2. Reviewed project state

Reviewed the project guide, roadmap, backlog, status, changelog, security and licensing notes, ADRs 0001–0004, operator and SDK docs, coordination records and both agents' implementation and review reports. Inspected the API, job registration, findings and identity modules, migration chain, and the final follow-up diff. The API exposes platform routes and an integration catalogue stub. Finding transitions have internal persistence and tests. The asset ingestion, role-protected inventory UI, connector, scanner, intelligence and AI workflows have no product entry point at this revision.

Agent 03 reproduced 119 backend tests, with 13 PostgreSQL cases skipped and one Starlette test-client deprecation warning. Alembic reported a single head, `0005_finding_decided_at`. Agent 02 reported 132 passing tests against PostgreSQL 17 with pgvector and a healthy development Compose run with pinned upstream images substituted for custom builds. Docker daemon access was unavailable under the governance sandbox, so the existing runtime and image evidence was reviewed. Hosted CI and a staging rehearsal remain outstanding. See the [Agent 02 follow-up report](../../.agent/reports/agent-02/2026-12-07-follow-up-review.md) and [Agent 01 runtime evidence](../../.agent/reports/agent-01/2026-12-07-agent-02-integration.md).

## 3. Reviewed Git commit

Reviewed `1fe568addea8edffde4394ae64ba42308b0c31cdd8d9b21f584db362fd1313f7` on the fetched `origin/claude/project-thread-1viaw2`. It includes Agent 01's local `8f5a7a8` and Agent 02's correction and cross-review. At fetch, `origin/main` still pointed to `49ea6f7`. The governance branch starts at the integration revision so existing source evidence and coordination history accompany the review.

## 4. Product maturity

Scale runs from 0, absent, to 5, production-ready with security and operational validation. Level 1 is documented, 2 prototype, 3 functional, and 4 independently verified and operational in a stated environment.

| Capability | Level | Evidence and limit |
| --- | --- | --- |
| Core platform health, migrations and jobs | 4 locally | Cross-agent PostgreSQL, Compose readiness and job-smoke evidence. Hosted CI, live staging authentication and recovery remain open. |
| Console and monitoring | 3 | Health dashboard and documented probe evidence. No operator-facing inventory or finding workflow. Prometheus still fails the image gate. |
| Identity, evidence and findings | 3 for internal functions | Schema and deterministic logic exercised by database tests. Independent review of the last correction and product entry points remain outstanding. |
| Audit | 3 for primitives | Structured events and append-only storage tested. No product write API exercises authorisation and audit end to end. |
| Connect, Intel, Scan and Exposure | 1 | Contracts and roadmap, with a placeholder integration catalogue. |
| Cortex, Copilot and Knowledge | 1 | Documented contracts and future governance requirements. |
| Compliance, risk prioritisation, reporting and remediation | 1 | Roadmap and model direction. |

## 5. Strategic alignment

The self-hosted application, optional components and deterministic data model support the product vision. The closest user outcome beyond platform health is a repeatable, read-only inventory with inspectable source and run history. The MVP still needs permissioned inventory, passive intelligence, unified findings, evidence, basic prioritisation, reporting, audit and monitoring. Keep advanced path analysis, broad compliance and AI outside the immediate delivery scope.

## 6. Architecture assessment

Keep the modular monolith, PostgreSQL and asynchronous worker plane. ADR 0001 supports the current footprint. ADR 0002's source and package provenance approach is proportionate, with build-time package drift managed through resolved-version SBOMs and scans. ADR 0003 supplies an outbound policy, with production network enforcement still to verify. ADR 0004 provides a viable provenance and lifecycle design. Its baseline needs cross-review, maintainer sign-off and a documented legacy-data behaviour. A separate graph or vector database has no evidenced near-term justification.

## 7. Security and governance assessment

Database grants, readiness and authentication hardening have local engineering evidence. Job and future write paths still need privilege and audit checks at their entry points. Staging must prove identity, TLS, restricted egress, credential isolation and recovery. No formal compliance assessment or production authorisation was in scope. Licence clearance for distributed images and the planned SDK contribution boundary remains open. See the [risk register](RISK_REGISTER.md).

## 8. Development process assessment

Cross-review caught exact-package pin fragility, late evidence ordering and a clock mismatch. The agents subsequently converged on one integration line. The final image-build evidence still depends on Agent 01's environment. Preserve the existing task, ADR and migration claim protocol and cite the exact revision and any environment overrides in each review. A few historical coordination entries cite old revision numbers. The current handover is the operational reference.

## 9. Identified risks

The immediate release risks are the Prometheus gate and absent hosted artifacts, unproven staging trust boundaries, and missing recovery evidence. Phase 1 risks are unknown or future-dated evidence, incorrect identity or provenance, and audit or job behaviour inferred from helper tests. Redis distribution and SDK contribution terms need specialist review. The [risk register](RISK_REGISTER.md) assigns owners and closure criteria.

## 10. Decisions requiring approval

Agent 03 issued conditional design approval for ADR 0004. Its existing maintainer baseline gate remains open. Production OIDC and egress require validation. Licensing strategy and exceptions require the human owner. No formal pending request files were present at review. Existing ADRs and review questions supplied the first decision records. See the [decision register](DECISION_REGISTER.md).

## 11. Recommended priorities

1. Agent 01 closes ARGUS-014d and prepares ARGUS-003 staging evidence. The maintainer coordinates exact-candidate hosted runs under ARGUS-022 and confirms access to staging.
2. Agent 01 independently reviews ARGUS-031. Agent 02 documents migration and rollback evidence and defines ARGUS-023/025 operational controls. The maintainer records the ADR 0004 baseline decision.
3. Agent 01 leads ARGUS-004 after baseline sign-off. Demonstrate fixture replay, atomic ingestion, conflict handling and provenance, and bound source clocks before connecting upstream data. Agent 02 cross-reviews.

## 12. Recommended roadmap adjustments

Keep the existing phases and add evidence-based exit criteria. Phase 0 should demonstrate a release-grade deployment with documented limits. Phase 1 should demonstrate a synthetic read-only inventory workflow from ingestion through a role-protected UI with source and run references. Keep advanced features gated on verified dependencies and distinguish planned scope from current maturity. See the [roadmap](../../ROADMAP.md).

## 13. Outstanding questions

- Which staging IdP, TLS endpoint and restricted egress environment can the maintainer authorise for ARGUS-003?
- Which exact images will go through hosted CI and who will attach the logs, SBOMs and scans?
- Does any supported pre-0005 dataset contain manual decisions needing explicit migration handling?
- Which exact Redis distribution terms apply, and what contribution terms can the maintainer adopt for the SDKs?

## 14. Required actions for Agent 01 and Agent 02

- Agent 01 owns image and staging evidence and is the independent reviewer for Agent 02's clock correction. Prepare repeatable inventory and provenance criteria for ARGUS-004.
- Agent 02 supplies supporting database evidence and prepares least-privilege broker and job-contract work. Independently validate Agent 01's release and ingestion evidence where available.
- See the task board and [Agent 01 message](../../.agent/messages/agent-03-to-agent-01.md) and [Agent 02 message](../../.agent/messages/agent-03-to-agent-02.md).
