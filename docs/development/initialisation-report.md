# ARGUS initialisation report

7 December 2026 · Phase 0 development stack verified on Docker Desktop and WSL 2.

## Docker and WSL recheck

Docker Desktop 4.102.0 ran Linux Docker Engine 29.10.1 with Compose 5.8.1. WSL 3.0.5.0 reported both Ubuntu and Docker Desktop as WSL 2 distributions. Testing used the existing local development environment.

| Check | Result |
| --- | --- |
| Compose startup | All eight long-lived core containers became healthy. The one-shot migration exited with code 0. |
| API and database | `/api/v1/ready` returned HTTP 200 with PostgreSQL, RabbitMQ and Redis all reporting `ok`. Anonymous system status access returned HTTP 401. The runtime role authenticated, could not create objects in the public schema and saw pgvector 0.8.7. Alembic reported `0001_platform (head)`. |
| Background processing | The backend published a Celery task to RabbitMQ and received the worker's RPC result. Celery Beat delivered its heartbeat to Redis. |
| Browser | All three Playwright tests passed through the Compose gateway, including live readiness, mobile navigation, saved preferences and local Swagger. |
| Native checks | Backend lint, format, typing and 10 tests passed. Frontend lint, format, typing, production build and four tests passed. MkDocs strict build and actionlint passed. |
| Production frontend image | Built locally. A temporary Nginx container served the dashboard, Swagger bundle and licence notices with HTTP 200. |
| Monitoring | Prometheus and Blackbox Exporter passed their health checks. Prometheus recorded `probe_success=1` for the gateway readiness route. |
| Application dependency security | npm audit and pip-audit found no known vulnerabilities in the tested package versions. |
| Image security | Generated CycloneDX SBOMs for eight distinct deployment images in `.argus-tools/recheck-images/`. Fixable findings persisted, including 6 high findings in the built backend image, 13 high findings in the built frontend image and the previously recorded critical pgvector finding. |

The eight core services and two monitoring services were left running. Only the gateway publishes a host port. ARGUS-002 passed locally. Image remediation and hosted CI remain open under ARGUS-014. [Dashboard](http://127.0.0.1:8080/) · [OpenAPI documentation](http://127.0.0.1:8080/api/v1/docs)

## Initialisation record

The following sections record the earlier initialisation run, before Docker and WSL were installed.

## Development environment

| Item | Detected |
| --- | --- |
| Operating system | Windows 11 Pro 24H2, Windows build 26100, PowerShell 7.6.9 |
| Resources | 12 logical processors, 31.9 GiB RAM and about 314 GiB free on the `D:` drive before provisioning |
| Repository location | `D:\Dev\ARGUS` |
| Git | 2.49.0.windows.1 with author identity and Git Credential Manager configured |
| GitHub | [Patgart/ARGUS](https://github.com/Patgart/ARGUS), `origin` uses HTTPS. Git Credential Manager listed the Patgart account. GitHub CLI was unavailable. |
| Default branch | `main`. Fetch and remote HEAD verified at `49ea6f7b15459f2db9ecd7dd8b6ebcfa6b4dd9862c7243f0fe1b1baad9993f32`. |
| Local development branch | `chore/project-foundation` |
| Node tooling | Node.js 24.15.0, npm 11.12.1 and pnpm 11.25.0 available. npm manages the frontend lock. |
| Python | Reused bundled CPython 3.12.14. The Windows Store alias could not launch an interpreter. |
| Containers | Standalone Compose v5.8.1 used for static validation. Docker Engine and WSL 2 were unavailable. Both WSL install invocations left WSL unavailable. |
| Configuration and ports | No listener was detected on ports 8080, 5173, 8000, 5432, 5672 or 6379 during discovery. Existing environment variable names were checked without collecting values. Local generated passwords are in the ignored `.env`. |

Installed uv 0.13.13, the locked Python and npm environments, Playwright Chromium, MkDocs 1.6.1, Trivy 0.76.2 and actionlint 1.7.12. The PGlite compatibility probe used transient workspace tooling. The backend lock at `apps/backend/uv.lock` and frontend lock at `apps/frontend/package-lock.json` record exact dependency versions.

## Changes and architecture

| Path | Change |
| --- | --- |
| `apps/backend/` | Configuration, SQLAlchemy, versioned FastAPI routes, local Swagger UI, request IDs, OIDC role checks, Alembic, Celery and tests |
| `apps/frontend/` | React and Material UI application, live health and version display, English and German localisation, theme and navigation, test and build instructions |
| `compose*.yml`, `deployment/`, `scripts/` | Pinned services, startup checks, private data network, database bootstrap, standalone migration job, hot reload, optional Prometheus checks and environment generation |
| `.github/` | Backend, frontend and Compose CI, dependency and image security checks, secret and licence checks, CycloneDX SBOM workflow, Dependabot and contribution templates |
| Root documentation, `docs/`, `mkdocs.yml` | Architecture and ADR, setup, deployment, testing, threat model, backup and recovery concept, extension SDK specifications, roadmap, backlog and project status |
| `LICENSES/`, `REUSE.toml`, `THIRD_PARTY_NOTICES.md` | AGPL, Apache and Creative Commons texts and SPDX scoping. The existing root licence was preserved. |

The central API is a modular monolith. PostgreSQL owns persistence and pgvector support. A one-shot migration role has schema permissions separate from the API role. RabbitMQ serves the independent Celery worker and scheduler. Redis stores interim state. One Nginx gateway publishes the UI and API on the same origin. Unimplemented integrations, domain modules, scanning and AI remain scoped to future phases.

## Application access

When Compose is running, the [dashboard](http://127.0.0.1:8080/), [OpenAPI documentation](http://127.0.0.1:8080/api/v1/docs) and [readiness route](http://127.0.0.1:8080/api/v1/ready) use the loopback gateway. Docker Engine was unavailable at `npipe:////./pipe/docker_engine`. The Compose startup attempt was blocked and no Docker containers were running. Temporary native development processes were stopped after testing.

## Verification

| Check | Result |
| --- | --- |
| Backend | Ruff lint and format, mypy and 10 pytest tests passed. Starlette issued one deprecation warning about the HTTPX test client. |
| Frontend | ESLint, Prettier, TypeScript, four Vitest tests and production build passed. The build emitted local Swagger assets and third-party notices. |
| Browser | Three Playwright tests passed against live native FastAPI and Vite processes. The dashboard displayed actual API degradation with unavailable data services, and mobile preferences and local Swagger worked. |
| Database | PostgreSQL-protocol connectivity, SQL bootstrap grants, pgvector and Alembic head `0001_platform` verified with isolated PGlite. Startup of the pinned PostgreSQL container and live credentials remain to be verified. |
| Compose | Development, production and monitoring configuration validated. Docker image builds, health checks and the mandatory broker and scheduler round trips require a working engine. |
| Workflows | actionlint passed. The workflows have yet to run on GitHub. |
| Documentation | MkDocs strict build passed and generated the site home and this report. |
| Secret and dependency checks | Trivy found no secrets in the staged foundation. npm audit and pip-audit found zero known package vulnerabilities. Trivy reported no high or critical npm licence policy findings. Python package and OS licence review remains part of distribution review. |

## Image security results

Trivy scanned the selected upstream images remotely, filtering for fixable high and critical package findings. Counts are scanner findings, including multiple affected packages for some advisories. Project-built images and their SBOMs require Docker.

| Image | High | Critical |
| --- | ---: | ---: |
| Nginx 1.30.8 Alpine | 13 | 0 |
| pgvector 0.8.7 with PostgreSQL 17 | 32 | 1 |
| RabbitMQ 4.2.9 Alpine | 7 | 0 |
| Redis 8.6.9 Alpine | 3 | 0 |
| Python 3.12.16 slim Bookworm | 6 | 0 |
| Node 24.23.0 Alpine (builder and development image) | 20 | 0 |
| Prometheus 3.16.0 (optional) | 2 | 0 |
| Blackbox exporter 0.30.0 (optional) | 0 | 0 |

The critical finding is `CVE-2025-68121` in the Go standard library embedded in the PostgreSQL image's `gosu` binary. The other pgvector variants tested retained the same finding. Track patches and rebuild and re-scan before distribution. The workflow retains its high and critical image gate.

## Local commits and next tasks

The foundation was committed as `e89c451124de9c927e28908fae0f7ec5954639a32f6526320a5623b17abf33e5`. This report is retained in a follow-up documentation commit. No commits were pushed.

1. Provision an administrator-enabled WSL 2 and Docker Desktop environment or an authorised Linux Docker Engine, then rerun the Compose, migration, worker, scheduler and browser checks for ARGUS-002.
2. Resolve and re-scan upstream image findings, generate SBOMs for built images and verify the hosted workflows under ARGUS-014.
3. Validate staging OIDC, TLS and recovery before production use, then start the Phase 1 asset identity and provenance model.
