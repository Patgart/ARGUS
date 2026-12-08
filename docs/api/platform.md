# Platform API

The OpenAPI UI lives at [`/api/v1/docs`](http://127.0.0.1:8080/api/v1/docs). The machine-readable specification is at `/api/v1/openapi.json`.

| GET route | Access | Behaviour |
| --- | --- | --- |
| `/api/v1/health` | Public | Liveness of the API process |
| `/api/v1/ready` | Public | Database, schema revision, broker and cache status with 503 on degradation. `schema` is `unavailable` when the database is not at the migration head shipped with the running build. |
| `/api/v1/version` | Public | Application version |
| `/api/v1/system/status` | `argus.admin` | Readiness and scheduler heartbeat |
| `/api/v1/inventory/assets` | `argus.admin` | Active assets with their identifiers and the current observation of each source record, including source, collection run status and completeness. Paged by asset ID: `limit` (1–200, default 50) and `after` (the `next_after` value of the previous page) |
| `/api/v1/integrations/types` | Public | Empty registry during Phase 0 |

Readiness results are cached and concurrent probes coalesced for `ARGUS_READINESS_CACHE_SECONDS` (default 5, maximum 60), so public polling cannot multiply database, broker and cache connections.

All responses include `X-Request-ID`. The same ID appears in the JSON request log and in audit records written during the request. The service accepts a valid UUID supplied by a caller and generates a new UUID otherwise. Authenticated calls use `Authorization: Bearer …`. The explicit local development identity is enabled only with the development overlay, `ARGUS_DEV_AUTH_ENABLED=true` and a private token of at least 32 characters. Production requires OIDC configuration and validates issuer, audience, expiration, signature and roles. One JWKS client per process caches signing keys. When the identity provider's keys cannot be fetched the API answers 503 with `Retry-After: 30` instead of 401, so clients keep valid tokens and retry.

## Current inventory

Observations are kept as history. For each source record, the inventory shows the observation with the latest source observation time, then the latest database recording time, then the greatest observation ID. A record that arrives late with an older observation time therefore does not replace a newer one. Two records from different sources, or two records from one source, appear separately under the same asset. The inventory shows source data, so it requires `argus.admin` until a separate reader role is decided.
