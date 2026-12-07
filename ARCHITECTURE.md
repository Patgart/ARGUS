# ARGUS architecture

ARGUS is a self-hosted exposure management platform. Phase 0 implements a FastAPI modular monolith, a React client, a single PostgreSQL database and a Celery execution plane.

```mermaid
flowchart LR
    Browser --> Gateway[Nginx gateway]
    Gateway --> UI[React]
    Gateway --> API[FastAPI]
    API --> DB[(PostgreSQL / pgvector)]
    API --> Cache[(Redis)]
    API --> Broker[RabbitMQ]
    Beat[Celery Beat] --> Broker
    Broker --> Worker[Celery worker]
    Worker --> Cache
```

The API owns domain decisions and exposes versioned contracts. Dedicated worker processes handle asynchronous work. Module boundaries will grow inside the monolith as the asset, vulnerability, finding, exposure, assessment, remediation, reporting and knowledge models arrive. Shared packages will hold contracts and deterministic normalisation, version matching and policy logic when there are consumers.

Connectors, scanner nodes, intelligence collectors and Cortex are independent future deployment units. The core will retain provenance and make deterministic risk decisions. Cortex may provide attributed suggestions and Copilot may retrieve permission-filtered context. Neither can overwrite authoritative records.

- [ADR 0001](docs/architecture/adr/0001-foundation.md)
- [ADR 0002 · PostgreSQL runtime image](docs/architecture/adr/0002-postgres-runtime-image.md)
- [ADR 0003 · Outbound connection policy](docs/architecture/adr/0003-outbound-connection-policy.md)
- [ADR 0004 · Core data model, provenance and finding lifecycle](docs/architecture/adr/0004-core-data-model.md) (proposed)
- [Data and deployment](docs/architecture/platform.md)
- [Extension contracts](docs/architecture/sdk-contracts.md)
