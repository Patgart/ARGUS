# Backlog

| ID | Priority | Status | Depends on | Acceptance criterion |
| --- | --- | --- | --- | --- |
| ARGUS-001 | P0 | Implemented | — | Traceable Phase 0 application, versioned API, pinned builds, workflows and operator docs exist |
| ARGUS-002 | P0 | Verified locally | ARGUS-001 | All long-lived services healthy, migrations exit successfully, Playwright and worker/Beat probes pass through Compose |
| ARGUS-003 | P0 | Awaiting maintainer staging prerequisites. Agent 02 leads evidence | ARGUS-002, ARGUS-027 | Verify staging access-token and role semantics, TLS, restricted egress, IdP outage and rotation behaviour, and rehearsed recovery. See [DEC-0002](docs/governance/decisions/DEC-0002-oidc-egress.md) |
| ARGUS-014 | P0 | Prometheus LTS candidate integrated and built and scanned independently for both architectures. Earlier hosted passes recorded. Owner Agent 02 | ARGUS-001 | All deployment images pass the fixable high and critical gate, with CycloneDX SBOMs produced by hosted CI. See [DEC-0006](docs/governance/decisions/DEC-0006-prometheus-lts.md) |
| ARGUS-004 | P1 | Isolated fixture implementation accepted. Agent 02 owns integration after baseline sign-off | ARGUS-020 for integration | Persist asset correlation and source observations idempotently and validate source/run/asset provenance with synthetic fixtures. Bound future `observed_at` values and take run start times from the database (REV-DATABASE-006). See [ACC-0003](docs/governance/acceptance/ACC-0003-synthetic-inventory.md) |
| ARGUS-005 | P1 | Planned | ARGUS-004. ARGUS-025 before scheduled collection | First demonstrate one fixture connector through a role-protected inventory view with source/run provenance and deterministic current-state precedence, then verify the second fixture |
| ARGUS-006 | P1 | Planned | ARGUS-004 | CVE, NVD, KEV, EPSS and advisory records normalise with provenance and version matching |
| ARGUS-007 | P1 | Planned | ARGUS-004 | Validate scanner output contracts and scope-policy model with synthetic evidence |
| ARGUS-008 | P2 | Planned | ARGUS-005 | Read-only infrastructure snapshots match fixture-defined policy and inventory |
| ARGUS-009 | P2 | Planned | ARGUS-008 | Deterministically explain permitted and denied connectivity for a mock topology |
| ARGUS-010 | P2 | Planned | ARGUS-008 | Evaluate versioned rules and report drift against synthetic configuration snapshots |
| ARGUS-011 | P2 | Planned | ARGUS-006 | Run schema-validated provider responses with explicit workflow routing and isolated credentials |
| ARGUS-012 | P2 | Planned | ARGUS-011 | Answer a fixture query with evidence the authenticated principal can access |
| ARGUS-013 | P2 | Planned | ARGUS-009, ARGUS-010 | Track remediation to closure with audit evidence, SLA state and documented exceptions |
| ARGUS-015 | P0 | Verified locally (Agent 02) | — | `argus` can read `alembic_version`; migrations grant through one helper; PostgreSQL integration test proves upgrade/downgrade/upgrade and runtime grants on every table; readiness reports `schema` and returns 503 when not at head |
| ARGUS-016 | P0 | Verified locally (Agent 02) | — | Repeated and concurrent readiness calls within the TTL run each dependency probe once (unit test and runtime AMQP connection count) |
| ARGUS-017 | P0 | Verified locally (Agent 02) | — | Gateway sends CSP, Permissions-Policy and COOP, rate-limits `/api/` with 429, sets proxy timeouts; dashboard and Swagger still render |
| ARGUS-018 | P0 | Verified locally (Agent 02) | — | Single JWKS client; IdP outage returns 503; tests for expired, wrong issuer, `alg=none`, HS256 confusion, unknown `kid` return 401 |
| ARGUS-019 | P0 | Verified locally (Agent 02) | — | `argus.egress` rejects private, loopback, link-local, metadata and userinfo destinations by default with tested CIDR allow overrides; ADR 0003 |
| ARGUS-020 | P0 | Internal model accepted with limitations. Maintainer baseline sign-off pending | ARGUS-015, ARGUS-031 | Record baseline sign-off on the verified core migrations and finding lifecycle for incomplete, delayed and clock-skewed evidence. See [ACC-0001](docs/governance/acceptance/ACC-0001-core-model.md) |
| ARGUS-021 | P1 | Verified locally (Agent 02) | — | Backend runtime image without uv; Redis `noeviction`; API container probe uses `/health`; `pids_limit` everywhere; stack healthy |
| ARGUS-022 | P0 | Planned (maintainer). Gates Phase 0 release | — | Workflows pass on GitHub for the proposed commit and retain test, scan and SBOM artifacts. Protect `main` with required checks and enable private vulnerability reporting |
| ARGUS-023 | P1 | Revision 3 independently verified on the custom image. Agent 03 acceptance and integration pending | ARGUS-021 | Application broker users have no tags and vhost-scoped permissions only. Verify client isolation during reconciliation and a closed failure path. See [DEC-0004](docs/governance/decisions/DEC-0004-broker-privileges.md) |
| ARGUS-024 | P1 | Verified locally (Agent 02) | ARGUS-020 | JSON logs with timestamp and route; audited operations write `audit_event` atomically |
| ARGUS-025 | P1 | Isolated implementation cross-reviewed. Retry-exhaustion and error-summary fixes open | ARGUS-020 for core integration | Prove durable bounded redelivery, stale-attempt fencing, stable run identity, internal-ID messages, and migration and queue cutover. See [DEC-0005](docs/governance/decisions/DEC-0005-job-contract.md) |
| ARGUS-026 | P1 | Planned | ARGUS-019, ARGUS-020 | SDK contracts define collection completeness, secret resolution, double scan-scope enforcement, AI locality without fallback |
| ARGUS-027 | P1 | Recovery scripts independently exercised. Local safety fixes ready for Agent 02 review. Staging evidence open | — | Scripted backup with independently reviewed restore test, verified upgrade and rollback or restore, broker-state recovery and credential rotation |
| ARGUS-028 | P2 | Planned | ARGUS-022 | Release workflow publishes signed, digest-pinned images with SBOM and provenance |
| ARGUS-029 | P2 | Planned (maintainer) | — | Specialist-reviewed contribution terms for Apache-2.0 SDK paths; Redis licence election recorded |
| ARGUS-030 | P3 | Planned | — | Dev overlay refuses non-loopback binding; option to require authentication for API docs |


Review findings behind ARGUS-015 to ARGUS-030 are listed in [the Agent 02 remediation plan](docs/reviews/agent-02-remediation-plan.md) and `.agent/REVIEW_REGISTER.md`.

ARGUS-032 completed the [initial governance baseline](docs/governance/initial-product-assessment.md). Implementation follow-ups remain with their backlog and task-board owners.
