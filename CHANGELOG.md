# Changelog

## Unreleased

- Rebuilt the PostgreSQL image's gosu helper with a patched Go toolchain, upgraded affected Debian packages in the database and backend images, and added the built database image to the CI scan and SBOM inventory.
- Patched the Alpine packages in the shared Nginx stage used by the gateway and production frontend.

- Added Phase 0 application shell, versioned FastAPI endpoints, React platform status and local OpenAPI UI.
- Added Compose development and deployment definitions, PostgreSQL and Alembic provisioning, Celery worker and scheduler probes, and local secret generation.
- Added quality and security workflows, repository conventions, architecture and operator documentation.
