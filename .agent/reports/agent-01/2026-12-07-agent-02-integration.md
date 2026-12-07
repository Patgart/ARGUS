# Agent 01 · Integration review and fixes · 2026-12-07

## Starting revision and review

Fast-forwarded `fix/agent-01-image-security` from `4f2050f` to Agent 02's published `ae5e059`. The branch contains merge `66d31ad`, the shared coordination history and Alembic head `0004_audit_event`. Agent 01 reviewed the core architecture, amended ADR 0004 and re-scoped ARGUS-004 to transactional asset and provenance ingestion. Maintainer ADR acceptance remains pending.

## Implementation

- `fa033d8` fixes REV-DATABASE-004. The initial PostgreSQL regression failed because a late absence overwrote a newer positive finding. The fix preserves late evidence and observation timestamps while protecting workflow state under the ADR's ordering rules.
- `bd33416` fixes REV-INFRASTRUCTURE-005 and REV-INFRASTRUCTURE-006 and completes the RabbitMQ and Redis portions of ARGUS-014c. PostgreSQL uses the immutable gosu 1.20 Git commit. Six derived images apply targeted package upgrades from signed repositories. CI rebuilds these images without cache before publishing SBOMs and applying the existing vulnerability gate.
- Deferred REV-INFRASTRUCTURE-007. The shared Nginx stage gives both web images identical patch selection, and the gateway target omits the Node build.

## Verification

| Check | Result |
| --- | --- |
| Backend pytest on disposable PostgreSQL | 131 passed, including upgrade/downgrade, runtime grants, audit transactions, synthetic auth/egress tests and the delayed-evidence regression. The existing Starlette TestClient deprecation warning remains. |
| Native checks | Ruff, formatting, mypy, four Vitest tests, ESLint, Prettier and production frontend build passed. |
| Six image builds | All built on Linux amd64. PostgreSQL reported gosu 1.20 with Go 1.26.11 and successfully switched to the PostgreSQL user. |
| Development and production overlays with monitoring | Both ran in isolated local projects. They reached `0004_audit_event` and passed API/schema readiness, RabbitMQ RPC echo, Beat heartbeat, Prometheus readiness probe and three Playwright tests per overlay. The initial production probe checked before its first successful scrape. The rerun waited for that scrape. |
| Trivy and SBOMs | Scanned eight runtime images with the fixable high and critical filter using the 2026-12-07 scan database. PostgreSQL, backend, gateway, frontend, RabbitMQ, Redis and Blackbox Exporter had zero findings at that threshold. Prometheus still reported two high findings. JSON and SBOMs are in `.argus-tools/agent01-integration-scans/`. |

## Outstanding work and handover

The Prometheus 3.16.0 monitoring image embeds the affected Go module. The checked patched stable image tags were absent from the queried registries. A stable image compatible with the existing TSDB volume or a tested source rebuild is needed to close the gate. Hosted CI, arm64, staging OIDC/TLS and the restore rehearsal are outstanding. [Official Prometheus releases](https://prometheus.io/download/) · [LTS release notes](https://github.com/prometheus/prometheus/releases/tag/v3.13.6)

The finding changes use the existing tables. The next unclaimed migration remains `0005_*`. Before wiring connectors to the new domain layer, complete the ARGUS-026 ingestion contract and ARGUS-004 provenance validation. The first write API should explicitly commit expected audit denials and roll back failed writes.
