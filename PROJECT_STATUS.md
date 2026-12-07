# Project status

## Phase 0 · Foundation

The application shell, versioned FastAPI API, React health dashboard, Alembic revision, worker and scheduler, Compose definitions, GitHub Actions and project documentation are in place. The optional monitoring overlay defines a Prometheus readiness probe. Asset and vulnerability data, active scanning, infrastructure connectors, Cortex and Copilot remain planned. See [Roadmap](ROADMAP.md) and [Backlog](BACKLOG.md).

## Verified locally

- Backend Ruff and mypy checks and 10 pytest tests passed, including fail-closed configuration and signed token validation.
- Frontend ESLint, Prettier, TypeScript, four Vitest tests and production build passed.
- Docker Desktop on WSL 2 built the images and started all eight core services. All eight passed their health checks, and the one-shot migration exited with code 0.
- Three Playwright tests passed through the Docker gateway. The dashboard displayed actual healthy readiness. The earlier native tests covered degraded readiness.
- The PostgreSQL runtime role authenticated with pgvector 0.8.7 and lacked schema creation privileges. Alembic reported `0001_platform (head)`. A Celery echo completed through RabbitMQ and Beat delivered its heartbeat to Redis.
- Development, production and monitoring Compose configurations passed validation. A temporary Nginx container served the built production frontend, Swagger bundle and licence notices.
- Both optional monitoring containers passed their health checks. Prometheus recorded `probe_success=1` for the gateway readiness route.
- npm and installed Python package audits found zero known vulnerabilities. The npm licence check found no high or critical policy findings and a secret scan of the staged foundation found no secrets.

## Agent 02 hardening batch (2026-12-07, verified locally)

Branch `review/agent-02-initial-assessment`, published as `claude/project-thread-1viaw2`. See the [review](docs/reviews/agent-02-initial-review.md) and [implementation report](.agent/reports/agent-02/2026-12-07-initial-hardening.md).

- Implemented and verified: runtime database grants and schema-head readiness (`0002_runtime_grants`), coalesced readiness probes, gateway CSP, Permissions-Policy and rate limits, shared JWKS client with 503 on IdP outage, outbound connection policy (ADR 0003), multi-stage backend image, liveness container probe, Redis `noeviction`, process limits.
- Implemented, design review required: core data model and finding lifecycle (ADR 0002 proposed, migration `0003_core_model`, `argus.domain`). No API endpoints or UI use it yet.
- Backend: 123 tests passed with PostgreSQL integration tests enabled (Ruff and mypy clean). Frontend: lint, 4 Vitest tests and build passed. Compose development stack healthy at `0003_core_model`, Celery smoke passed, three Playwright tests passed against the development stack and against the production frontend image with the strict CSP.
- Not verified by Agent 02: hosted GitHub workflows, Trivy image scans.

## Open acceptance checks

- Resolve fixable vulnerabilities reproduced by local image scans, including the critical finding in pgvector. CycloneDX SBOMs were generated locally. GitHub-hosted CI and artifact uploads remain pending.
- Validate the Ubuntu deployment with a real staging OIDC provider and TLS endpoint. Optional capabilities beyond the monitoring probe are design contracts.

See the [initialisation report](docs/development/initialisation-report.md) for the local environment, verification detail and blockers.
