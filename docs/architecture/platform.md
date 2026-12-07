# Platform deployment and data

| Route | Port | Purpose |
| --- | --- | --- |
| Host loopback → gateway | 8080 by default | UI and versioned API |
| Gateway → frontend | 5173 | Vite or static build |
| Gateway → API | 8000 | FastAPI |
| API / migration job → PostgreSQL | 5432 | Readiness and schema changes |
| API / worker / scheduler → RabbitMQ | 5672 | Job exchange and test results |
| API / worker → Redis | 6379 | Temporary scheduler state |
| API → configured OIDC JWKS | 443 | Signing-key verification |

The edge network connects the gateway, frontend and API. The internal data network connects the API and background plane to PostgreSQL, RabbitMQ and Redis. Bind only the gateway port. The production overlay uses the static frontend and requires HTTPS OIDC settings. TLS terminates outside the Compose stack.

PostgreSQL and RabbitMQ use named volumes. Redis stores disposable state. Compose builds the [PostgreSQL runtime image](adr/0002-postgres-runtime-image.md) with a patched privilege helper. On an empty database volume the bootstrap script provisions pgvector and separate runtime and migration roles. The migration role owns Alembic state and may create objects in the application schema. New migrations must grant the runtime role only the access needed for the corresponding API. Versioned migrations establish the data model. Asset, finding and knowledge tables arrive in subsequent phases.

Run one Beat process per environment. It schedules a heartbeat consumed by the worker, which refreshes a TTL in Redis. The API reports a degraded state if a database, broker or cache probe fails. Scheduler heartbeat detail is available through the authenticated status route.

## Optional Compose profiles

Enable the optional Prometheus readiness probe with `docker compose -f compose.yml -f compose.dev.yml -f deployment/compose/monitoring.yml --profile monitoring up -d --wait`. It stores seven days of probe data and publishes no ports. Query `probe_success` from the Prometheus container on port 9090. OpenTelemetry and Grafana are planned.

The other profile names below are reserved for future service definitions under `deployment/compose/`.

| Profile | Planned service boundary |
| --- | --- |
| `active-scanning` | Independently administered scanner nodes |
| `collectors` | Read-only infrastructure collectors |
| `intelligence` | Advisory ingestion and feed workers |
| `ai` | Optional Cortex gateway and inference providers |
| `knowledge` | Indexing and embedding workers |
| `object-storage` | S3-compatible service or external endpoint |
| `secrets` | Local OpenBao or external secrets provider |
| `monitoring` | Prometheus and a readiness probe, with OpenTelemetry and Grafana planned |

## Recovery

Record backup objectives with the operator before deployment. Back up PostgreSQL using consistent encrypted backups, retain the role and extension bootstrap configuration, and test restoration on an isolated instance. Protect the environment configuration and secrets under a separate backup policy. Recreate Redis on recovery. Review queued work before restoring RabbitMQ state to avoid replaying actions. Verify the migration head, API readiness and Celery smoke test before reopening traffic.
