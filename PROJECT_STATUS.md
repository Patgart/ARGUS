# Project status

## Phase 0 · Foundation

The application shell, versioned FastAPI API, React health dashboard, Alembic revision, worker and scheduler, Compose definitions, GitHub Actions and project documentation are in place. The optional monitoring overlay defines a Prometheus readiness probe. Asset and vulnerability data, active scanning, infrastructure connectors, Cortex and Copilot remain planned. See [Roadmap](ROADMAP.md) and [Backlog](BACKLOG.md).

## Verified locally

- Backend Ruff and mypy checks and 10 pytest tests passed, including fail-closed configuration and signed token validation.
- Frontend ESLint, Prettier, TypeScript, four Vitest tests and production build passed.
- Three Playwright tests passed against native FastAPI and Vite processes. The dashboard displayed actual degraded readiness while the data services were absent.
- Alembic reached `0001_platform` against a temporary PGlite PostgreSQL wire-protocol instance with pgvector. Static Compose validation passed for development, production and monitoring overlays.
- npm and installed Python package audits found zero known vulnerabilities. The npm licence check found no high or critical policy findings and a secret scan of the staged foundation found no secrets.

## Open acceptance checks

- Provision Docker Engine with Linux containers. Build and start the Compose stack and verify gateway access, service health, the PostgreSQL image and authenticated role connections, migration, RabbitMQ round trip, Beat heartbeat and Prometheus probe.
- Resolve fixable vulnerabilities reported in upstream images and scan the final built images. GitHub-hosted CI, SBOM uploads and the image gate are pending execution.
- Validate the Ubuntu deployment with a real staging OIDC provider and TLS endpoint. Optional capabilities beyond the monitoring probe are design contracts.

See the [initialisation report](docs/development/initialisation-report.md) for the local environment, verification detail and blockers.
