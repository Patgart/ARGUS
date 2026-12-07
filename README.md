# ARGUS

ARGUS (Automated Risk Governance and Unified Scanning) is a self-hosted vulnerability and exposure management platform. Phase 0 provides the application shell, live platform health, schema migration and asynchronous worker foundation. The [roadmap](ROADMAP.md) covers asset discovery, vulnerability scanning, intelligence, exposure analysis and optional AI.

## Quick start

Start Docker with Linux containers and Docker Compose. From the repository root, create a local environment once with `./scripts/init-env.ps1` in PowerShell 7 or `sh scripts/init-env.sh` on Linux.

```sh
docker compose -f compose.yml -f compose.dev.yml up -d --build --wait
```

- [Dashboard](http://127.0.0.1:8080/)
- [API documentation](http://127.0.0.1:8080/api/v1/docs)
- [API readiness](http://127.0.0.1:8080/api/v1/ready)

See [Development](DEVELOPMENT.md) for quality checks, [Architecture](ARCHITECTURE.md) for component boundaries and [Project status](PROJECT_STATUS.md) for verified functionality. The [Ubuntu installation concept](docs/installation/ubuntu.md) describes the production overlay.

Core source uses AGPL-3.0-only. Documentation uses CC-BY-4.0. See [Third-party notices](THIRD_PARTY_NOTICES.md) for other licensing boundaries.
