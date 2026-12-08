# Agent 02 · Remediation plan

Source: [initial review](agent-02-initial-review.md). Task IDs continue the backlog numbering (`ARGUS-015` onwards). Ownership and live status are tracked in `.agent/TASK_BOARD.md`; this plan records intent and acceptance criteria.

## Priority order

Priorities follow the review brief: critical security, data integrity, fundamental architecture, high-severity security, broken core functionality, operational blockers, tests, maintainability, performance, feature completion, new functionality, cosmetics. There are no critical findings, so data integrity comes first.

| Order | Task | Findings | Priority | Owner | Depends on |
| ---: | --- | --- | --- | --- | --- |
| 1 | ARGUS-015 Runtime grants, schema-head readiness, PostgreSQL integration tests | REV-DATABASE-001, REV-DATABASE-002, REV-TESTING-001 | P0 | Agent 02 | — |
| 2 | ARGUS-016 Readiness single-flight cache | REV-SECURITY-001 | P0 | Agent 02 | — |
| 3 | ARGUS-017 Gateway CSP, Permissions-Policy, rate limits, timeouts | REV-SECURITY-002 | P0 | Agent 02 | — |
| 4 | ARGUS-018 Shared JWKS verifier, 503 on IdP outage, negative auth tests | REV-SECURITY-003, REV-TESTING-002 | P0 | Agent 02 | — |
| 5 | ARGUS-019 Outbound connection (egress) policy module and ADR 0003 | REV-SECURITY-010 | P0 | Agent 02 | — |
| 6 | ARGUS-020 ADR 0004 core data model, schema and deterministic finding lifecycle | REV-ARCHITECTURE-001 | P0 | Agent 02 | ARGUS-015 |
| 7 | ARGUS-021 Container hygiene: multi-stage backend, Redis `noeviction`, `/health` container probe, `pids_limit` | REV-INFRASTRUCTURE-001, REV-SECURITY-006, REV-ARCHITECTURE-003, REV-INFRASTRUCTURE-004 | P1 | Agent 02 | — |
| 8 | ARGUS-022 Publish, run hosted CI, protect `main` | REV-DEVSECOPS-001 | P1 | Maintainer | — |
| 9 | ARGUS-023 Least-privilege RabbitMQ users | REV-SECURITY-005 | P1 | Unassigned | ARGUS-021 |
| 10 | ARGUS-024 Structured logging and audit events | REV-SECURITY-009, REV-OPERATIONS-002 | P1 | Unassigned | ARGUS-020 |
| 11 | ARGUS-025 Internal job contract (idempotency, leases, limits) ADR | REV-ARCHITECTURE-002 | P1 | Unassigned | ARGUS-020 |
| 12 | ARGUS-026 Contract updates: connector completeness, scanner scope, AI locality | REV-INTEGRATION-001, REV-SCANNING-001, REV-AI-001 | P1 | Unassigned | ARGUS-019, ARGUS-020 |
| 13 | ARGUS-027 Backup, restore, rotation and upgrade runbooks with scripts | REV-OPERATIONS-001 | P1 | Unassigned | — |
| 14 | ARGUS-028 Release pipeline with signed, digest-pinned images | REV-INFRASTRUCTURE-002, REV-DEVSECOPS-002 | P2 | Unassigned | ARGUS-022 |
| 15 | ARGUS-029 Licensing: DCO/CLA review and Redis election | REV-LICENSING-001, REV-LICENSING-002 | P2 | Maintainer | — |
| 16 | ARGUS-030 Dev overlay guard and authenticated docs option | REV-SECURITY-007, REV-SECURITY-008 | P3 | Unassigned | — |
| — | ARGUS-014 Image vulnerabilities (existing) | REV-INFRASTRUCTURE-003 | P0 | Agent 01 | — |
| — | ARGUS-003 Staging OIDC validation (existing) | REV-SECURITY-004 | P0 | Agent 01 | — |

## Acceptance criteria

**ARGUS-015.** `alembic upgrade head` grants `SELECT` on `alembic_version` to `argus`. Migrations use one helper to grant explicit privileges. An integration test applying `deployment/postgres/bootstrap.sql` verbatim proves upgrade, downgrade and re-upgrade work and that every table in `public` has a grant to `argus`. `/api/v1/ready` reports `schema: unavailable` and 503 when the database revision differs from the code's head. CI runs the integration tests against a PostgreSQL service container.

**ARGUS-016.** Concurrent and repeated readiness calls within a configurable TTL (default 5 s) execute each dependency probe once. Unit test proves it. Runtime retest shows AMQP connections bounded by time, not request count.

**ARGUS-017.** Gateway responses carry a strict CSP (with a scoped variant for Swagger UI), `Permissions-Policy`, `Cross-Origin-Opener-Policy`; `/api/` is rate-limited with 429 responses; explicit proxy timeouts and body size. Dashboard and Swagger render. HSTS responsibility documented for the TLS proxy.

**ARGUS-018.** One JWKS client per application. JWKS fetch failure returns 503 with `Retry-After`. Tests cover expired, wrong issuer, wrong audience, `alg=none`, HS256 with the public key, unknown `kid` and non-list roles, each returning 401.

**ARGUS-019.** `argus.egress` validates outbound URLs: HTTPS by default, no userinfo, allowed ports, every DNS-resolved address checked, private, loopback, link-local and unique-local ranges denied unless explicitly allowed by CIDR, metadata addresses always denied. Unit tests with a synthetic resolver. ADR 0003 records the policy, including network-level egress recommendations. JWKS fetching is validated through the policy at startup.

**ARGUS-020.** ADR 0004 accepted. A migration creates collection runs, assets, scoped identifiers, observations, vulnerabilities, findings, append-only evidence and finding events with foreign keys, unique constraints and indexes, and grants the runtime role only what the API needs. A deterministic lifecycle module is covered by tests proving: failed, partial or out-of-scope runs never resolve findings; duplicate reports from two sources yield one finding with two evidence records; an IP identifier never merges assets on its own; manual states (risk accepted, false positive, mitigated) are not overwritten by absence; reappearance reopens resolved findings.

**ARGUS-021.** Runtime backend image contains no `uv` binary; Redis uses `noeviction`; the API container health check uses `/health`; `pids_limit` set on all services; Compose stack healthy and smoke test passes.

**ARGUS-022.** Both workflows pass on GitHub; `main` requires them; private vulnerability reporting and secret scanning push protection are enabled.

**ARGUS-023.** Application broker users have no tags and only vhost-scoped permissions; administrative credentials are not mounted into application containers; upgrade note for existing volumes.

**ARGUS-024.** API and worker emit JSON logs with timestamp, level, request ID and route template. Audited operations write an `audit_event` in the same transaction.

**ARGUS-025.** ADR defines idempotency keys, `acks_late`, time limits, retry policy and queue routing; heartbeat task conforms.

**ARGUS-026.** `sdk-contracts.md` updated with collection-run completeness, secret-resolution boundary, double scope enforcement for scans and AI provider locality without fallback.

**ARGUS-027.** Scripts for backup and restore with an automated restore test into a throwaway instance; documented rotation commands for each credential; upgrade and rollback procedure.

## Deliberately not planned now

- Replacing Celery and RabbitMQ: the cost of the current stack is acceptable while tasks use an internal contract (ARGUS-025). Revisit if operating the broker becomes a burden.
- Frontend feature pages: blocked on the data model (ARGUS-020) and authentication (REV-FRONTEND-001).
- Vendor connectors: blocked on ARGUS-019 and ARGUS-020.
