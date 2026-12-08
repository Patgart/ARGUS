# Changelog

## Unreleased

- Added transactional inventory ingestion with source and run provenance (ARGUS-004) and a paged current-inventory API, `GET /api/v1/inventory/assets`, with deterministic precedence between observations of a record (ARGUS-005).
- The broker now gives applications a single untagged account limited to the `argus` virtual host. On every start it resets that account from `.env` with client connections closed, so existing broker volumes lose the old administrator tag and grants on other virtual hosts without manual steps, and a changed `ARGUS_BROKER_PASSWORD` applies on restart (DEC-0004).
- Restore now keeps the previous database as `argus_before_restore` until the restored stack is ready, and database password rotation prepares the new `.env` before it changes the roles. The recovery guide covers draining the broker (ARGUS-027).
- Updated RabbitMQ and Redis runtime libraries, and switched custom runtime builds to targeted security upgrades from signed repositories. PostgreSQL now builds gosu from its upstream Git commit.
- Preserved newer finding workflow decisions when older evidence arrives after them, while retaining the evidence and correcting first and last detection timestamps.
- Verification now accepts only collection runs that started after the request, compared on the database clock, so skewed scanner clocks cannot block or fake a verification (migration `0005_finding_decided_at`).

- Added JSON logging for API and workers with route templates instead of raw paths, security events for failed authentication, and an append-only audit trail for manual finding status changes (migration `0004_audit_event`).
- Added the core data model for provenance, assets, findings and append-only evidence with a deterministic finding lifecycle (ADR 0004, proposed).
- Added an outbound connection policy that blocks internal and metadata destinations unless explicitly allowed, applied to JWKS fetching (ADR 0003). An identity provider on a private address now needs `ARGUS_EGRESS_ALLOW_NETWORKS`.
- Fixed the runtime database role lacking access to migrated tables; readiness now reports the schema revision.
- Hardened the gateway with Content-Security-Policy, Permissions-Policy, rate limits and timeouts.
- Readiness probes are cached and coalesced; IdP outages return 503 instead of 401.
- Slimmed the backend runtime image, switched the API container health check to liveness, set Redis to `noeviction` and added process limits.
- Rebuilt the PostgreSQL image's gosu helper with a patched Go toolchain, upgraded affected Debian packages in the database and backend images, and added the built database image to the CI scan and SBOM inventory.
- Patched the Alpine packages in the shared Nginx stage used by the gateway and production frontend.

- Added Phase 0 application shell, versioned FastAPI endpoints, React platform status and local OpenAPI UI.
- Added Compose development and deployment definitions, PostgreSQL and Alembic provisioning, Celery worker and scheduler probes, and local secret generation.
- Added quality and security workflows, repository conventions, architecture and operator documentation.
