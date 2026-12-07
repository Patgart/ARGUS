# Development

Use Git, Docker Engine with Linux containers, and Docker Compose v2 or newer. Run the stack from the repository root. Start with at least 4 CPUs, 8 GB of available RAM and 20 GB of disk for images and volumes.

Generate the local configuration once. PowerShell 7 uses `./scripts/init-env.ps1`. Linux and WSL use `sh scripts/init-env.sh`. The scripts generate independent passwords and refuse to replace an existing `.env`. Adjust `ARGUS_PORT` when 8080 is occupied.

```sh
docker compose -f compose.yml -f compose.dev.yml config --quiet
docker compose -f compose.yml -f compose.dev.yml up -d --build --wait
docker compose -f compose.yml -f compose.dev.yml ps -a
```

Check the migration with `docker compose -f compose.yml -f compose.dev.yml logs argus-migrate` and expect exit code 0 in `ps -a`. Run the end-to-end worker probe from the backend container.

```sh
docker compose -f compose.yml -f compose.dev.yml exec -T argus-backend python -m argus.smoke
```

The Vite and Uvicorn processes watch source code. Rebuild after changing dependencies, Vite configuration or container instructions. After editing migrations, run `docker compose -f compose.yml -f compose.dev.yml run --rm argus-migrate` before using schema-dependent changes. Keep the existing volumes when restarting. The database and broker initialise credentials on first boot. Rotate passwords in the running services before updating their configuration.

The database, backend, gateway, production frontend, broker and cache images use digest-pinned bases and targeted upgrades from signed distribution repositories. Refresh the package layers with `docker compose build --no-cache` to take newer fixes. CI scans the rebuilt images and records the installed package versions in CycloneDX SBOMs. The gateway and production frontend share the `nginx-runtime` stage. Rebuild and scan both targets when it changes.

## Native quality checks

Use Python 3.12 with uv 0.13.13 and Node 24 with npm. From `apps/backend` run:

```sh
uv sync --locked --no-install-project
uv run --no-sync ruff check
uv run --no-sync ruff format --check
uv run --no-sync mypy
uv run --no-sync python -m pytest
# Optional PostgreSQL integration tests against a disposable loopback server:
# docker run -d --rm --name argus-it-db -e POSTGRES_PASSWORD=<generated> -p 127.0.0.1:55432:5432 pgvector/pgvector:0.8.7-pg17
# ARGUS_TEST_DATABASE_ADMIN_URL=postgresql://postgres:<generated>@127.0.0.1:55432/postgres uv run --no-sync python -m pytest
uv run --no-sync alembic upgrade head --sql
```

From `apps/frontend` run:

```sh
npm ci
npm run lint
npm run format:check
npm test
npm run build
npx playwright install chromium --only-shell
npm run e2e
```

The browser tests expect the Compose stack on port 8080. Set `ARGUS_E2E_URL` for another address. For a native smoke run, start FastAPI with `ARGUS_ENVIRONMENT=development` and local test-only database and broker configuration. Run Vite with `ARGUS_VITE_API_TARGET=http://127.0.0.1:8000`. Set `ARGUS_E2E_DEGRADED=1` when intentionally testing without the data services.

See the [Windows and WSL2 instructions](docs/development/windows-wsl2.md), [testing strategy](docs/development/testing.md) and [API contract](docs/api/platform.md).
