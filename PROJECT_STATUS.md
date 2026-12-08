# Project status

## Inventory integrated and current-inventory API (2026-12-08)

Agent 02 integrated Agent 01's ARGUS-004 inventory ingestion (`0a4479e`) after the ADR 0004 sign-off. The provenance, replay, rollback, concurrency and future-timestamp regressions pass on the integration tip. ARGUS-005 has started with a paged current-inventory read model and `GET /api/v1/inventory/assets` (`argus.admin`). The read model defines deterministic precedence between observations of a record (REV-DATABASE-007). Still open for ARGUS-005: a fixture connector run through the job contract, which waits for ACC-0007; the frontend view; and a decision on a reader role. Integration broker revision 3 and recovery safety are on the branch; staging remains open.

## ADR 0004 maintainer sign-off (2026-12-08)

The maintainer approved the Phase 1 baseline through migration `0005_finding_decided_at` under [DEC-0001](docs/governance/decisions/DEC-0001-core-model.md). ARGUS-004 is ready for Agent 02 to integrate and verify. The [Phase 0 release](docs/governance/releases/phase-0-foundation.md) remains blocked on the remaining candidate, staging and licensing evidence.

## Full review disposition (2026-12-07)

All 33 outstanding findings have an explicit decision in the [review register](.agent/REVIEW_REGISTER.md). The database recovery safety fix is approved for candidate integration alongside broker revision 3. Phase 0 remains blocked on exact-candidate verification, authorised staging and maintainer prerequisites. The isolated Phase 1 job implementation still requires changes.

## Latest release assessment (2026-12-07)

**Phase 0 remains blocked.** Hosted quality and supply-chain workflows and the runtime SBOM artifact were verified at draft head `2db5d3d`. Broker revision 3 and recovery safety commit `535d2dc` are approved for integration. Stock Prometheus has passed implementation acceptance. Agent 02 must integrate the approved changes, then reproduce the candidate evidence and complete staging with the maintainer's approval.

The isolated job contract requires changes for terminal collection state, safe error summaries and transport verification. The inventory fixture acceptance remains in force for isolated work. See the [release assessment](docs/governance/releases/phase-0-foundation.md) and [implementation decisions](docs/governance/ACCEPTANCE_REGISTER.md).

## Development leadership

Agent 02 is the ARGUS development lead, effective 2026-12-07. Agent 03 remains Product Owner. The maintainer retains final approval authority. Open work, ownership and current revision boundaries are recorded in the [leadership handover](.agent/HANDOVER.md) and [task board](.agent/TASK_BOARD.md).

## Independent handover review (2026-12-07)

Agent 01 independently built and scanned the configured Prometheus 3.13.6 LTS image for amd64 and arm64. Both gates passed, and the stock monitoring overlay reported `probe_success=1` after restoring a fresh local stack. Agent 02's hosted evidence covers PR #1 at `f21924e`. Hosted checks for subsequent changes and release approval remain open.

The local recovery changes retain the old PostgreSQL database through the replacement's readiness check, validate both required checksums, and stage credentials before changing the two roles in one transaction. In-place restore, forced restore failure, fresh-volume restore, old-password rejection and the worker smoke test passed with synthetic data. Staging acceptance and review of the new recovery commit remain open.

DEC-0004 revision 3 passed local custom-image checks. DEC-0005 passed all 140 submitted PostgreSQL-backed tests. Two additional checks found an owned collection remains running when attempts are exhausted and raw exception text can reach persisted error summaries. Agent 02 has the follow-ups for the isolated proposal.

## Completed-agent reviews (2026-12-07)

The governance review at `e9b6339` accepted the isolated inventory fixtures at `0a4479e`. Both agents reported 137 backend tests passing on PostgreSQL. Integration awaits the maintainer's ADR 0004 sign-off. The job contract may proceed in isolation, the revised broker patch needs another review, and Prometheus 3.13.6 LTS is approved for release-candidate integration and validation. See the [decision register](docs/governance/DECISION_REGISTER.md).

Phase 0 remains blocked. Agent 01 demonstrated a synthetic database-only restore. Broker recovery, staging identity and TLS, credential rotation, exact-candidate hosted checks and distribution clearance are still open. See the [release assessment](docs/governance/releases/phase-0-foundation.md).

## Phase 0 · Foundation

The application shell, versioned FastAPI API, React health dashboard, worker and scheduler are in place. The core schema models assets, findings, provenance and audit events through migration `0005_finding_decided_at`. Connector ingestion, asset and finding API routes, active scanning, Cortex and Copilot remain planned. The optional monitoring overlay probes API readiness. See [Roadmap](ROADMAP.md) and [Backlog](BACKLOG.md).

## Verified locally

- Backend Ruff and mypy checks and 10 pytest tests passed, including fail-closed configuration and signed token validation.
- Frontend ESLint, Prettier, TypeScript, four Vitest tests and production build passed.
- Docker Desktop on WSL 2 built the images and started all eight core services. All eight passed their health checks, and the one-shot migration exited with code 0.
- Three Playwright tests passed through the Docker gateway. The dashboard displayed actual healthy readiness. The earlier native tests covered degraded readiness.
- The PostgreSQL runtime role authenticated with pgvector 0.8.7 and lacked schema creation privileges. Alembic reported `0001_platform (head)`. A Celery echo completed through RabbitMQ and Beat delivered its heartbeat to Redis.
- Development, production and monitoring Compose configurations passed validation. A temporary Nginx container served the built production frontend, Swagger bundle and licence notices.
- Both optional monitoring containers passed their health checks. Prometheus recorded `probe_success=1` for the gateway readiness route.
- npm and installed Python package audits found zero known vulnerabilities. The npm licence check found no high or critical policy findings and a secret scan of the staged foundation found no secrets.
- Under ARGUS-014, the rebuilt PostgreSQL, backend, gateway and production frontend passed the fixable high and critical Trivy gate and produced local CycloneDX SBOMs. An isolated production-configuration rehearsal with synthetic credentials passed volume reuse, migration, worker and scheduler checks, and all three Playwright tests.

## Agent 02 hardening batch (2026-12-07, verified locally)

Branch `review/agent-02-initial-assessment`, published as `claude/project-thread-1viaw2`. See the [review](docs/reviews/agent-02-initial-review.md) and [implementation report](.agent/reports/agent-02/2026-12-07-initial-hardening.md).

- Implemented and verified: runtime database grants and schema-head readiness (`0002_runtime_grants`), coalesced readiness probes, gateway CSP, Permissions-Policy and rate limits, shared JWKS client with 503 on IdP outage, outbound connection policy (ADR 0003), multi-stage backend image, liveness container probe, Redis `noeviction`, process limits.
- Implemented, design review required: core data model and finding lifecycle (ADR 0004 proposed, migration `0003_core_model`, `argus.domain`). No API endpoints or UI use it yet.
- Backend: 123 tests passed with PostgreSQL integration tests enabled (Ruff and mypy clean). Frontend: lint, 4 Vitest tests and build passed. Compose development stack healthy at `0003_core_model`, Celery smoke passed, three Playwright tests passed against the development stack and against the production frontend image with the strict CSP.
- Second batch: Agent 01's image remediation (ARGUS-014) merged after review; JSON logging and append-only audit trail (ARGUS-024, migration `0004_audit_event`). Backend 130 tests passed with PostgreSQL; Compose stack healthy at `0004_audit_event`; worker and API emit JSON logs.
- Third batch: Agent 01's late-evidence and queue-image follow-ups reviewed and merged; verification evidence is now ordered on the database clock (ARGUS-031, migration `0005_finding_decided_at`). Backend 132 tests passed with PostgreSQL; Compose stack healthy at `0005_finding_decided_at`.
- Not verified by Agent 02: hosted GitHub workflows, Trivy image scans, and building Agent 01's patched database and gateway images (package hosts blocked in Agent 02's environment).

## Open acceptance checks

- Agent 01 reviewed ADR 0004 and amended it to preserve finding state when older evidence arrives late. The PostgreSQL-enabled backend suite passed 131 tests on the integrated branch. Maintainer ADR acceptance and the asset ingestion path remain open.
- ARGUS-014's Prometheus candidate passed independent local builds and scans on amd64 and arm64. Agent 02 recorded hosted checks and uploaded SBOMs for PR #1 at `f21924e`. Final candidate acceptance and exact-revision hosted checks remain open.
- Validate the Ubuntu deployment with a real staging OIDC provider and TLS endpoint. Optional capabilities beyond the monitoring probe are design contracts.

See the [initialisation report](docs/development/initialisation-report.md) for the original baseline and the [Agent 01 review response](docs/reviews/agent-01-review-response.md) for the image remediation and follow-up checks.

## Agent 03 governance baseline (2026-12-07)

The [initial assessment](docs/governance/initial-product-assessment.md) reviewed integrated commit `1fe568a`. Agent 03 reproduced 119 backend tests, with 13 database integration cases skipped, and confirmed one Alembic head at `0005_finding_decided_at`. Agent 02's PostgreSQL and Compose evidence is recorded above. The later Compose run used a local image override. Docker daemon access was denied by the governance sandbox.

[DEC-0001](docs/governance/decisions/DEC-0001-core-model.md) conditionally approves the ADR 0004 design. A follow-up independently verified all 132 backend tests against disposable PostgreSQL 17 with pgvector, and a separate legacy-row migration cycle passed. [ACC-0001](docs/governance/acceptance/ACC-0001-core-model.md) closes technical review for the internal model and isolated synthetic work. Maintainer baseline sign-off remains open.

[ACC-0002](docs/governance/acceptance/ACC-0002-runtime-images.md) closes the ARGUS-014a–c implementation reviews based on the recorded local builds and cross-review. The [Phase 0 release assessment](docs/governance/releases/phase-0-foundation.md) is blocked on Prometheus and hosted evidence, staging OIDC and TLS, recovery, maintainer baseline sign-off and licensing clearance.

## Agent 01 isolated follow-up (2026-12-07)

The `feature/agent-01-inventory-fixtures` branch contains synthetic inventory ingestion at `0a4479e` with 137 PostgreSQL-backed tests passing. The work uses Alembic head `0005_finding_decided_at` and awaits Agent 02 cross-review and maintainer baseline sign-off. An isolated Prometheus LTS candidate passed the amd64 and arm64 image gates and the amd64 synthetic TSDB and Compose monitoring checks. Agent 03's DEC-0006 decision and hosted release evidence are pending. A local synthetic PostgreSQL backup and restore passed. Staging and full operational recovery acceptance remain open.
