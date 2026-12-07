# Changelog

## Unreleased

- Added the core data model for provenance, assets, findings and append-only evidence with a deterministic finding lifecycle (ADR 0002, proposed).
- Added an outbound connection policy that blocks internal and metadata destinations unless explicitly allowed, applied to JWKS fetching (ADR 0003). An identity provider on a private address now needs `ARGUS_EGRESS_ALLOW_NETWORKS`.
- Fixed the runtime database role lacking access to migrated tables; readiness now reports the schema revision.
- Hardened the gateway with Content-Security-Policy, Permissions-Policy, rate limits and timeouts.
- Readiness probes are cached and coalesced; IdP outages return 503 instead of 401.
- Slimmed the backend runtime image, switched the API container health check to liveness, set Redis to `noeviction` and added process limits.

- Added Phase 0 application shell, versioned FastAPI endpoints, React platform status and local OpenAPI UI.
- Added Compose development and deployment definitions, PostgreSQL and Alembic provisioning, Celery worker and scheduler probes, and local secret generation.
- Added quality and security workflows, repository conventions, architecture and operator documentation.
