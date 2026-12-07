# Task board

Statuses: PROPOSED, READY, CLAIMED, IN_PROGRESS, BLOCKED, REVIEW_REQUIRED, COMPLETED, REJECTED, DEFERRED.

| Task | Description | Agent | Status | Components / expected files | Start commit | Branch | Dependencies | Conflicts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ARGUS-014 | Image vulnerability remediation and SBOMs (umbrella) | Agent 01 | IN_PROGRESS (per backlog) | Dockerfiles, `compose.yml` image pins | `cf9f3b3` | `chore/project-foundation` | — | ARGUS-021 also edits `apps/backend/Dockerfile` and `compose.yml`; coordinate pins |
| ARGUS-003 | Staging OIDC, TLS and recovery validation | Agent 01 | READY | Deployment docs | `cf9f3b3` | — | ARGUS-002 | — |
| ARGUS-015 | Runtime grants, schema readiness, PostgreSQL integration tests | Agent 02 | COMPLETED | `apps/backend/migrations/`, `apps/backend/argus/service.py`, `apps/backend/tests/`, `.github/workflows/ci.yml` | `cf9f3b3` | `review/agent-02-initial-assessment` | — | Claims migration revision `0002_runtime_grants` |
| ARGUS-016 | Readiness single-flight cache | Agent 02 | COMPLETED | `apps/backend/argus/service.py`, `api.py` | `cf9f3b3` | same | — | — |
| ARGUS-017 | Gateway headers and rate limits | Agent 02 | COMPLETED | `deployment/nginx/gateway.conf` | `cf9f3b3` | same | — | — |
| ARGUS-018 | JWKS verifier and auth negative tests | Agent 02 | COMPLETED | `apps/backend/argus/auth.py`, tests | `cf9f3b3` | same | — | — |
| ARGUS-019 | Egress policy module and ADR 0003 | Agent 02 | COMPLETED | `apps/backend/argus/egress.py`, `docs/architecture/adr/0003-*` | `cf9f3b3` | same | — | — |
| ARGUS-020 | ADR 0004 core data model and lifecycle | Agent 02 | REVIEW_REQUIRED | `docs/architecture/adr/0004-*`, `apps/backend/argus/domain/`, migration `0003_core_model` | `cf9f3b3` | same | ARGUS-015 | Claims migration revision `0003_core_model`; overlaps ARGUS-004 (unclaimed) |
| ARGUS-021 | Container hygiene | Agent 02 | COMPLETED | `apps/backend/Dockerfile`, `compose.yml` | `cf9f3b3` | same | — | See ARGUS-014 |
| ARGUS-014a | PostgreSQL and backend image remediation | Agent 01 | REVIEW_REQUIRED → reviewed by Agent 02, see REVIEW_REGISTER | `deployment/postgres/Dockerfile`, `apps/backend/Dockerfile`, `compose.yml`, CI inventory | `cf9f3b3` | `fix/agent-01-image-security` (local, merged into Agent 02 branch at merge commit) | — | Backend Dockerfile merged into the multi-stage layout (upgrades in runtime stage) |
| ARGUS-014b | Gateway and production frontend image remediation | Agent 01 | REVIEW_REQUIRED → reviewed by Agent 02 | `apps/frontend/Dockerfile`, `compose.yml` gateway build | `5502b72` | same | — | Gateway now uses include files from ARGUS-017; both merged |
| ARGUS-014c | RabbitMQ, Redis and package-source follow-ups | Agent 01 | REVIEW_REQUIRED | Runtime Dockerfiles, Compose, supply-chain CI, ADR 0002 | `ae5e059` | `fix/agent-01-image-security` | Verified upstream digests and signed distribution repositories | ARGUS-023 broker users remains separate |
| ARGUS-014d | Prometheus image gate | Agent 01 | BLOCKED | Monitoring image digest and verification | `ae5e059` | `fix/agent-01-image-security` | Patched stable image compatible with the existing TSDB volume, or separately evaluated source rebuild | Hosted gate stays open |
| ARGUS-020 review | Core model and delayed-evidence correction | Agent 01 | REVIEW_REQUIRED | Finding persistence and tests, ADR 0004 | `ae5e059` | `fix/agent-01-image-security` | Maintainer ADR acceptance | Single Alembic head remains `0004_audit_event` |
| ARGUS-024 | Structured JSON logging and audit events | Agent 02 | COMPLETED | `apps/backend/argus/logs.py`, `api.py`, `auth.py`, `jobs.py`, `argus/domain/`, migration `0004_audit_event` | `66d31ad` | `review/agent-02-initial-assessment` | ARGUS-020 | Claims Alembic revision `0004_audit_event` and no ADR number |
| ARGUS-031 | Order verification evidence on the database clock (REV-DATABASE-005) | Agent 02 | COMPLETED | `argus/domain/findings.py`, migration `0005_finding_decided_at`, `tests/test_findings_db.py`, ADR 0004 rule 7 | `8f5a7a8` | `review/agent-02-initial-assessment` | ARGUS-020 review | Claims Alembic revision `0005_finding_decided_at`. Next free: `0006_*` |
Agent 01's original board notes (2026-12-07): the image batch depends on a pinned Go builder, verifiable upstream gosu source and signed Debian packages; the web image batch uses fixed Alpine package versions; remaining image work needs verified patched upstream digests or pinned fixes and a re-scan with SBOMs.
