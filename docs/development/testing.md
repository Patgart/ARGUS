# Testing strategy

Backend tests use a FastAPI test client and injected dependency fakes. Keep configuration, error handling, authentication and domain rules covered by unit tests. Use PostgreSQL for migration and persistence tests. Use isolated synthetic data for provider fixtures.

Frontend tests cover platform status, transport failures, locale persistence and module placeholders. Playwright checks the actual HTTP contract through the gateway as well as navigation and local API documentation. The optional native degraded test verifies the UI during infrastructure failure.

Container verification waits for startup health, checks API readiness, confirms a migrated PostgreSQL instance and runs a Celery RPC echo and scheduled heartbeat. CI uses an ephemeral project and generated secrets. Branch protections and repository-specific required checks are configured in GitHub administration.
