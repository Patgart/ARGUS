# ADR 0001 · Single application and isolated execution plane

Status: accepted for Phase 0.

Use FastAPI and PostgreSQL for the central application, with Alembic as the schema authority. Provision the pgvector extension in the database image and bootstrap it through a migration. Start the API only after migrations succeed. Use RabbitMQ and Celery for background work, Redis for temporary state, and a single Beat process for periodic tasks. Independently scaled workers can later move to separate queues and hosts without moving domain logic out of the monolith.

Expose the React client and versioned API from one gateway origin. Place data services on an internal network and publish only the gateway port. A build-stage frontend packages static files for non-development use.

Model future plugins through normalised contracts. Require licences and permissions to be reviewed before bundling a provider, engine, feed or template. Enable Cortex separately and preserve deterministic operation with all optional capabilities absent.
