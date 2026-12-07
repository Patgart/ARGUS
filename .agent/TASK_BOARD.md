# Task board

Statuses: PROPOSED, READY, CLAIMED, IN_PROGRESS, BLOCKED, REVIEW_REQUIRED, COMPLETED, REJECTED, DEFERRED.

| Task | Description | Agent | Status | Components / expected files | Start commit | Branch | Dependencies | Conflicts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ARGUS-014 | Image vulnerability remediation and SBOMs | Agent 01 | IN_PROGRESS (per backlog) | Dockerfiles, `compose.yml` image pins | `cf9f3b3` | `chore/project-foundation` | — | ARGUS-021 also edits `apps/backend/Dockerfile` and `compose.yml`; coordinate pins |
| ARGUS-003 | Staging OIDC, TLS and recovery validation | Agent 01 | READY | Deployment docs | `cf9f3b3` | — | ARGUS-002 | — |
| ARGUS-015 | Runtime grants, schema readiness, PostgreSQL integration tests | Agent 02 | IN_PROGRESS | `apps/backend/migrations/`, `apps/backend/argus/service.py`, `apps/backend/tests/`, `.github/workflows/ci.yml` | `cf9f3b3` | `review/agent-02-initial-assessment` | — | Claims migration revision `0002_runtime_grants` |
| ARGUS-016 | Readiness single-flight cache | Agent 02 | IN_PROGRESS | `apps/backend/argus/service.py`, `api.py` | `cf9f3b3` | same | — | — |
| ARGUS-017 | Gateway headers and rate limits | Agent 02 | IN_PROGRESS | `deployment/nginx/gateway.conf` | `cf9f3b3` | same | — | — |
| ARGUS-018 | JWKS verifier and auth negative tests | Agent 02 | IN_PROGRESS | `apps/backend/argus/auth.py`, tests | `cf9f3b3` | same | — | — |
| ARGUS-019 | Egress policy module and ADR 0003 | Agent 02 | IN_PROGRESS | `apps/backend/argus/egress.py`, `docs/architecture/adr/0003-*` | `cf9f3b3` | same | — | — |
| ARGUS-020 | ADR 0002 core data model and lifecycle | Agent 02 | IN_PROGRESS | `docs/architecture/adr/0002-*`, `apps/backend/argus/domain/`, migration `0003_core_model` | `cf9f3b3` | same | ARGUS-015 | Claims migration revision `0003_core_model`; overlaps ARGUS-004 (unclaimed) |
| ARGUS-021 | Container hygiene | Agent 02 | IN_PROGRESS | `apps/backend/Dockerfile`, `compose.yml` | `cf9f3b3` | same | — | See ARGUS-014 |
