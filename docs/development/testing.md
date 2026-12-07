# Testing strategy

Backend tests use a FastAPI test client and injected dependency fakes. Keep configuration, error handling, authentication and domain rules covered by unit tests. Use PostgreSQL for migration and persistence tests. `tests/test_database.py` runs only when `ARGUS_TEST_DATABASE_ADMIN_URL` points at a disposable loopback PostgreSQL server with pgvector. It applies `deployment/postgres/bootstrap.sql`, migrates up, down and up again, and checks runtime grants and the readiness schema probe. It drops and recreates the `argus` and `argus_migrator` roles and the `argus_it` database, so never point it at a server holding data. CI provides a service container. Use isolated synthetic data for provider fixtures.

The isolated ARGUS-004 fixture tests call `start_collection_run` and `ingest_observation` inside PostgreSQL transactions under the runtime role. They cover replay, source scoping, conflicting identifiers, transaction rollback, concurrent strong matches and timestamp validation. Run them with the disposable PostgreSQL setup in `DEVELOPMENT.md`. The fixture service has no connector, job or API registration.

Frontend tests cover platform status, transport failures, locale persistence and module placeholders. Playwright checks the actual HTTP contract through the gateway as well as navigation and local API documentation. The optional native degraded test verifies the UI during infrastructure failure.

Container verification waits for startup health, checks API readiness, confirms a migrated PostgreSQL instance and runs a Celery RPC echo and scheduled heartbeat. CI uses an ephemeral project and generated secrets. Branch protections and repository-specific required checks are configured in GitHub administration.
