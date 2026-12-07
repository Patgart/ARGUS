# Extension SDK specifications

The SDKs are design contracts for later phases. Each public SDK and external API client library will use Apache-2.0. Internal adapters use AGPL-3.0-only. Published contracts must be versioned and include synthetic conformance fixtures.

## Connector SDK

Accept a provider instance ID, bounded settings and a secret reference. Expose connection testing and capability and API version discovery. Collection returns typed pages of normalised records with a provider cursor, observed time, provider instance and source record identifier. Implement bounded retry, rate-limit and pagination handling with cancellation and per-instance health. Full and incremental synchronisation use idempotent upserts and only advance a cursor after durable ingestion. Production connectors use read-only scopes.

## Scanner SDK

Define asset IDs, policy references, normalised evidence records, timestamps, source identity and health for independently deployed scanner nodes. Authorisation policy, target ownership, allowed scope, exclusion lists, maintenance windows and isolated credential references belong at the deployment boundary. Accept test fixtures as normalised imports during foundation work. The core retains provenance and validates result schemas before accepting evidence.

## AI provider SDK

Model discovery returns provider-scoped IDs and capabilities. A workflow selects a provider instance, model, input schema, output schema and budget. Calls include principal and trace context, timeouts, streaming policy and validated structured responses. Use the same abstraction for local Ollama and OpenAI-compatible endpoints. Ingest embeddings through permission-scoped jobs using pgvector. Treat provider results and retrieved content as untrusted. Keep prompt revisions, workflow routing and outputs attributable. Suggestions have no write path to authoritative findings, risk scores or source records.
