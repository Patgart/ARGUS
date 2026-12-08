# Agent 02 · Initial review and hardening batch · 2026-12-07

## Summary

Completed the Phase A review, the remediation plan and the coordination structure, then implemented ARGUS-015 to ARGUS-021: database grants and schema readiness, readiness amplification fix, gateway hardening, JWKS handling, an outbound connection (SSRF) policy, container hygiene, and the proposed core data model with a deterministic finding lifecycle.

## Starting state

Branch `chore/project-foundation` at `cf9f3b3` (Agent 01, local only, clean tree). GitHub `main` held only the initial commit.

## Findings addressed

Resolved and verified locally: REV-DATABASE-001, REV-DATABASE-002, REV-TESTING-001, REV-SECURITY-001, REV-SECURITY-002, REV-SECURITY-003, REV-TESTING-002, REV-SECURITY-010, REV-INFRASTRUCTURE-001, REV-ARCHITECTURE-003, REV-INFRASTRUCTURE-004. Partial: REV-SECURITY-006 (eviction policy; authentication open). Implemented, review required: REV-ARCHITECTURE-001.

## Features implemented

- Schema revision check in readiness and on the dashboard.
- `argus.egress` outbound policy.
- `argus.domain` (identity correlation, lifecycle rules, finding persistence) and migration `0003_core_model`.

## Modified components

`apps/backend/argus/{api,auth,config,service,schema,egress,probe}.py`, `apps/backend/argus/domain/`, `apps/backend/migrations/versions/0002_*`, `0003_*`, `apps/backend/tests/`, `apps/backend/Dockerfile`, `apps/frontend/src/{api,Overview,locale}.ts(x)`, `apps/frontend/e2e/platform.spec.ts`, `deployment/nginx/`, `compose.yml`, `compose.dev.yml`, `.env.example`, `.github/workflows/ci.yml`, ADR 0004 and 0003, operator and API docs.

## Architectural decisions

- Per-table explicit runtime grants enforced by tests instead of default privileges (DEC-004).
- Readiness single-flight cache in the API layer, TTL configurable.
- CSP split: strict production policy, Swagger-only relaxation, development policy through the dev overlay.
- Egress policy as an application module plus recommended network-level controls; a mandatory egress proxy was considered and left optional (ADR 0003).
- Workflow status separated from detection confidence; strong vs weak identifiers; absence only resolves from conclusive runs (ADR 0004, proposed).

## Security improvements

See above. Remaining risks: RabbitMQ administrator credential shared by apps (REV-SECURITY-005), no audit log (REV-SECURITY-009), DNS rebinding window for JWKS until network egress is restricted, Redis without authentication, rate limiting per proxy address behind a TLS proxy unless `real_ip` is configured.

## Validation

| Command | Result |
| --- | --- |
| `uv run ruff check`, `ruff format --check`, `mypy` | Passed |
| `ARGUS_TEST_DATABASE_ADMIN_URL=… pytest` (pgvector 0.8.7-pg17 container) | 123 passed |
| `pytest` without database | 119 passed, 4 skipped |
| `npm run lint`, `npm test`, `npm run build` | Passed, 4 tests |
| `docker compose -f compose.yml -f compose.dev.yml up --build --wait` (with local uv override, see review section 5) | 8 services healthy, migration exit 0, head `0003_core_model` |
| `python -m argus.smoke` | Passed |
| Playwright 3 tests, dev stack and production frontend image | Passed, no CSP violations |
| Readiness load test, 400 requests at 100 concurrency | 423 → 1 probe cycle of AMQP connections; p95 1.02 s → 0.11 s |
| Burst of 300 API requests at 40 concurrency | 66 × 200, 234 × 429 |
| Redis stopped | API container stayed healthy; readiness 503; recovered to 200 |

## Git commits

`be1d2ec`, `b074302`, `d37b420`, `988bf53`, `e337158`, `a0d157d`, `d9facfc`, `1ebb8c6`, plus this documentation commit.

## Outstanding issues

- Hosted CI has not run; the CI workflow now needs a PostgreSQL service container (added) and should be watched on first run.
- ADR 0004 needs review by Agent 01 and the maintainer. ARGUS-004 (asset identity) overlaps ARGUS-020 and should be closed or re-scoped after that review.
- ARGUS-023 to ARGUS-030 remain open.

## Next steps

1. Agent 01 / maintainer review of ADR 0004; adjust before any connector writes data.
2. ARGUS-024 audit events and structured logs (prerequisite for the first write API).
3. ARGUS-026 SDK contract updates (completeness, scope, locality), then a synthetic fixture importer exercising `argus.domain` end to end.
4. ARGUS-023 least-privilege broker users.

## Handover

See `.agent/HANDOVER.md` and MSG-AGENT02-002.
