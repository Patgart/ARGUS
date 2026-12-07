# Agent 01 development report · 2026-12-07

## Starting state

The clean foundation branch was `chore/project-foundation` at `cf9f3b3`, ahead of the local `main` branch. Development continued on `fix/agent-01-image-security` from that verified foundation. The existing loopback stack reported healthy readiness, and both the Celery echo and Beat heartbeat passed. The Agent 02 bundle contained no review changes.

## Changes and decisions

- ARGUS-014 remediated REV-SUPPLY-001 by building checksum-verified gosu 1.20 with digest-pinned Go 1.26.11. The PostgreSQL entrypoint and storage layout carry over from the original base image. See [ADR 0002](../../../docs/architecture/adr/0002-postgres-runtime-image.md).
- ARGUS-014 partially remediated REV-SUPPLY-002 through explicit package upgrades in the PostgreSQL and backend images and the shared Alpine Nginx stage. The workflow builds the resulting four images before scanning and producing SBOMs. The existing gate remains in effect.
- The package upgrades come from signed distribution repositories. Package pins require refresh when their fixed versions are superseded. Only local disposable stacks used the refreshed images during verification.

## Validation

| Check | Result |
| --- | --- |
| `docker compose build` | PostgreSQL, backend, gateway and production frontend built on Linux amd64. |
| Compose `config --quiet` | Development, production and monitoring configurations passed. |
| Fresh development stack | Eight services healthy and migration exit 0. pgvector 0.8.7 present. Only the migration role could create objects in the public schema. |
| Isolated production-configuration rehearsal | Eight core and two monitoring services healthy. Both Nginx configuration checks passed. The gateway served licence notices and rejected anonymous access to the protected status route. |
| Existing PostgreSQL volume | A vector written with the original pgvector image remained readable after replacing the database image in an isolated project. |
| `alembic current` and `python -m argus.smoke` | `0001_platform (head)`, RabbitMQ RPC echo and Beat heartbeat passed. |
| Native checks | Ruff lint and format, mypy, 10 pytest tests, ESLint, Prettier, 4 Vitest tests and the frontend production build passed. |
| `npm run e2e` | Three tests passed on each of the development and production overlays. An earlier run started before the first test gateway was listening and hit connection refusals. The rerun waited for readiness. |
| `trivy image` | All four rebuilt images passed the fixable high and critical gate. CycloneDX SBOMs and JSON scan reports are under the ignored `.argus-tools/recheck-images/` directory. The vulnerability database snapshot was updated at 07:04 UTC on 2026-12-07. |
| `actionlint` and `mkdocs build --strict` | Workflows and documentation passed. |

The sandboxed pytest process stalled. The same suite passed when run with local execution approval. Starlette reported the existing test-client dependency deprecation warning.

## Local implementation commits

- `5502b72` · Patch PostgreSQL and backend runtime dependencies.
- `3c2dde7` · Patch the shared Nginx runtime.

## Open work and handover

The recheck found seven fixable high findings in RabbitMQ, three in Redis and two in Prometheus. The RabbitMQ and Redis findings affect Alpine 3.23 packages. The Prometheus findings are in its embedded `golang.org/x/net` module. Verify refreshed upstream digests and compare local patches where upstream images still carry the affected packages. Hosted CI, artifact upload and an arm64 build remain pending. ARGUS-003 still requires a real staging OIDC provider, TLS and a restore rehearsal.

The [handover](../../HANDOVER.md) requests independent review of the completed image changes. Asset identity and provenance remain the next planned product work after the P0 checks.
