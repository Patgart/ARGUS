# Agent 02 · Initial independent project review

| Item | Value |
| --- | --- |
| Reviewer | Agent 02 |
| Review date | 2026-12-07 (UTC) |
| Reviewed branch | `chore/project-foundation` (Agent 01, local only at review start) |
| Reviewed commit | `cf9f3b3ff09aacf738856b4a485e453f14887a48d26607a51c518ded3324a476` |
| Review branch | `review/agent-02-initial-assessment`, published as `claude/project-thread-1viaw2` with the maintainer's approval |
| Status | Complete for Phase 0. Re-review required when domain modules arrive. |

## 1. Executive summary

ARGUS is at **Phase 0**. The repository contains a well-built platform shell: a FastAPI API with five read-only routes, a React status dashboard, an Alembic baseline that only verifies pgvector, a Celery worker and Beat process that exchange a heartbeat, an Nginx gateway, a hardened Compose stack and CI workflows. None of the product capabilities in the vision (assets, vulnerabilities, findings, scanning, integrations, exposure analysis, Cortex) exist in code yet. The documentation is honest about this, and I found no fabricated statistics, no misleading dashboards and no undocumented features.

I independently reproduced Agent 01's verification claims: backend lint, typing and 10 tests, frontend lint, formatting, 4 tests and build, `pip-audit` and `npm audit`, and a full Compose start in which all eight long-lived services became healthy, the migration exited 0 and the Celery smoke test passed. The engineering baseline (pinned digests, non-root read-only containers, `cap_drop: ALL`, an internal data network, loopback binding, fail-closed OIDC configuration, separate DB roles) is better than typical for a project at this stage.

The review found **no critical defects**. The most important findings are structural and must be resolved **before** Phase 1 adds real data:

1. **REV-DATABASE-001 (HIGH, confirmed at runtime):** the runtime database role cannot read any object the migration role creates, including `alembic_version`. The first domain migration would break the API or invite overly broad grants.
2. **REV-ARCHITECTURE-001 (HIGH):** the core data model (asset identity, observation provenance, collection completeness, vulnerability/finding/evidence separation, finding lifecycle) is undefined. Every roadmap phase depends on it, and getting it wrong is the largest long-term risk to the product.
3. **REV-SECURITY-010 (HIGH, architectural):** there is no outbound-connection (SSRF) control, and the API container has unrestricted egress through the non-internal `edge` network. Phase 1 connectors and Phase 7 AI providers introduce configurable URLs.
4. **REV-SECURITY-001 (MEDIUM, confirmed):** the public readiness route opens new database, broker and cache connections on every request. 400 requests produced 423 AMQP connections.

| Severity | Count |
| --- | ---: |
| CRITICAL | 0 |
| HIGH | 3 |
| MEDIUM | 16 |
| LOW | 11 |
| INFORMATIONAL | 6 |

## 2. Reviewed Git commit and branch

- `main` on GitHub contains only `49ea6f7 Initial commit` (README and AGPL licence).
- All Agent 01 work existed only on the local branch `chore/project-foundation` in `D:\Dev\ARGUS` (3 commits: `e89c451`, `a922b1b`, `cf9f3b3`). The working tree was clean and no stash existed.
- A Codex checkpoint ref (`refs/codex/turn-diffs/...`) identifies Agent 01's tooling. It was not used.
- To avoid touching Agent 01's working copy, I created a Git bundle of the local repository, reviewed and developed in an isolated clone, and branched `review/agent-02-initial-assessment` from `cf9f3b3`.

## 3. Review scope

All 87 tracked files: root documentation, ADR 0001, `docs/`, backend source, migrations and tests, frontend source and tests, Dockerfiles, all Compose files, Nginx, PostgreSQL bootstrap, monitoring configuration, init scripts, GitHub workflows, Dependabot and REUSE metadata. The product vision in the review brief was used as the target against which suitability was assessed.

Out of scope because absent: integrations, scanners, intelligence ingestion, exposure analysis and AI code. For those areas I reviewed the design contracts (`docs/architecture/sdk-contracts.md`, `ROADMAP.md`, the threat model) instead of code.

## 4. Review methodology

- Line-by-line source review of every tracked file.
- Native execution of all documented quality checks.
- Runtime validation of the Compose development stack in an isolated Docker engine, using synthetic, freshly generated credentials.
- Targeted, non-destructive runtime experiments: role privilege probe on a throwaway table, readiness load test against loopback, dependency outage test, request size and method tests, header inspection, Vite exposure checks, container privilege inspection.
- Reading of library source where behaviour depended on it (PyJWT JWKS refresh behaviour).
- No external systems were contacted other than package and image registries. No scans were run. No real credentials were used.

## 5. Detected development environment

| Item | Value |
| --- | --- |
| Agent 01 host (from repository docs) | Windows 11, Docker Desktop 4.102 on WSL 2, Docker Engine 29.10.1, Compose 5.8.1 |
| Agent 02 review host | Ephemeral Linux container, Docker Engine 29.9.3, Compose 5.7.1, Python 3.12 (uv 0.11.32 for native checks), Node 22.23.5 |
| Network | Outbound HTTPS through a policy proxy. `ghcr.io` blob storage was blocked, so the backend image could not be built verbatim. |

Deviation: to build the backend image I used an **uncommitted local override** that installs uv 0.13.13 from PyPI instead of copying it from `ghcr.io`, and mounts the proxy CA as a BuildKit secret. Application layers, base image digests and the lockfile were unchanged. Node 22 rather than 24 was used natively; the frontend checks passed with an engine warning only. The container build used the pinned Node 24 image.

## 6. Current implementation state

| Capability | State | Evidence |
| --- | --- | --- |
| Liveness, readiness, version routes | Implemented and verified | Unit tests, runtime curl |
| OIDC bearer validation and `argus.admin` role | Implemented, verified with synthetic keys only | `test_oidc_validates_signature_audience_and_roles` |
| Development token identity | Implemented and verified | Unit tests |
| Request correlation and sanitised 500 | Implemented and verified | Unit tests |
| Alembic migration job and role separation | Implemented, verified, **defective for future tables** | REV-DATABASE-001 |
| Celery worker, Beat heartbeat | Implemented and verified | `argus.smoke` passed at runtime |
| React status dashboard, i18n (en/de), themes | Implemented and verified | Vitest, Playwright (Agent 01), manual curl |
| Navigation to 9 product modules | Placeholder, clearly labelled "In development" | `App.tsx` |
| `/integrations/types` | Placeholder returning `[]` | `api.py:140` |
| Optional Prometheus readiness probe | Implemented, not re-verified by Agent 02 | Agent 01 report |
| Image vulnerability scanning and SBOM | Implemented in CI workflow, never run on GitHub | REV-DEVSECOPS-001 |
| Assets, vulnerabilities, findings, evidence | Documented as planned, missing | — |
| Connectors, scanners, intelligence, exposure, Cortex, Copilot | Documented as planned, missing | — |
| Audit logging | Missing | REV-SECURITY-009 |
| Backup and restore tooling | Documented as concept, missing | REV-OPERATIONS-001 |

## 7. Architecture assessment

**Modular monolith (ADR 0001).** The right choice. One API owning domain decisions, with connectors, scanners and AI as separately deployable units, matches the vision and keeps authoritative decisions deterministic. I endorse it.

**Execution plane.** Celery with RabbitMQ, Redis and a Beat process adds four runtime containers to deliver a heartbeat. The choice is defensible for later distributed workloads, but job semantics (idempotency, time limits, late acknowledgement, retries, durable results) are undefined (REV-ARCHITECTURE-002). PostgreSQL-backed queues would remove two services; I do not recommend switching now, because the current stack works and the cost of switching later stays low as long as tasks are written against an internal job contract rather than Celery primitives.

**Data architecture.** Absent beyond the baseline revision. The design docs say the right things (provenance, idempotent upserts, cursors advanced after durable ingestion), but do not define asset identity, collection completeness or finding lifecycle. These decide whether ARGUS produces trustworthy results (REV-ARCHITECTURE-001). I propose ADR 0004.

**Boundaries.** The `edge`/`data` split is sound. Weaknesses: the API sits on the non-internal `edge` network and therefore has unrestricted egress (REV-SECURITY-010), and the Docker health check for the API uses the dependency readiness probe (REV-ARCHITECTURE-003).

**Optional components.** AI is absent, so it is trivially optional. pgvector is installed unconditionally and migration 0001 requires it (REV-ARCHITECTURE-004).

**Overengineering.** None significant. Code is compact and direct. The only premature element is the reserved Compose profile table, which is documentation only.

## 8. Security assessment

Strengths: fail-closed configuration (production refuses to start without HTTPS OIDC settings; development auth requires development mode and a 32+ character token), RS256 pinning, required `iss`/`aud`/`exp`/`sub` claims, constant-time dev token comparison, sanitised error responses, `no-store` caching, minimal containers with all capabilities dropped and read-only roots where practical, loopback-only gateway, internal data network, distinct generated secrets, `.env` git- and docker-ignored, `persist-credentials: false` and SHA-pinned actions in CI.

Weaknesses are mainly missing controls that Phase 1 needs (egress control, audit logging, least-privilege broker and cache access) plus resource amplification on the public readiness route and incomplete gateway headers. See findings REV-SECURITY-001 to REV-SECURITY-010.

OWASP API Security Top 10 (2023) mapping at Phase 0: API1/BOLA and API3/BOPLA are not yet applicable (no objects). API2 Broken Authentication: sound, minor gaps (REV-SECURITY-003, -004). API4 Unrestricted Resource Consumption: REV-SECURITY-001, -002. API7 SSRF: REV-SECURITY-010. API8 Security Misconfiguration: REV-SECURITY-005, -006, -007. API9 Improper Inventory: endpoints documented, OK. LLM risks (OWASP Top 10 for LLM Applications 2025): not applicable until Cortex exists; design requirements recorded in REV-AI-001.

## 9. Functional assessment

Every visible UI control works: navigation, language selection, theme toggle, refresh, retry, API documentation link. Nine of ten navigation entries lead to a clearly labelled "In development" page, which satisfies the requirement that unimplemented features are identified as such. The dashboard reports real readiness from the API, including a degraded state, and shows no fabricated numbers.

## 10. Code quality assessment

High. Strict mypy, Ruff including Bandit-derived `S` rules, Prettier, ESLint with hooks rules, typed API client with runtime response validation, abort handling and timeouts in the frontend, explicit error boundary. Minor issues: logging builds JSON strings inside Uvicorn's text formatter (REV-OPERATIONS-002), `Dependencies()` reads settings in its constructor and is hard to test (REV-TESTING-001).

## 11. Infrastructure assessment

Compose is carefully hardened: digest-pinned images, `init`, `no-new-privileges`, `cap_drop: ALL`, read-only roots and tmpfs for stateless services, memory and CPU limits, health-gated startup ordering, one-shot migration job, internal data network, only the gateway published on loopback. All eight services became healthy in my run.

Gaps: no `pids_limit`; the backend runtime image ships the uv binary and requires `ghcr.io` to build (REV-INFRASTRUCTURE-001); the production overlay builds images on the target host rather than deploying signed, scanned artifacts (REV-INFRASTRUCTURE-002); image vulnerability results reported by Agent 01 (including a critical Go stdlib CVE in `gosu` in the pgvector image) could not be re-validated here (REV-INFRASTRUCTURE-003).

## 12. Testing assessment

| Suite | Result (Agent 02, 2026-12-07) |
| --- | --- |
| Backend `ruff check`, `ruff format --check`, `mypy` | Passed |
| Backend `pytest` | 10 passed, 1 deprecation warning (Starlette HTTPX test client) |
| Backend `alembic upgrade head --sql` | Passed |
| Backend `pip-audit --strict --local` | No known vulnerabilities |
| Frontend lint, format, Vitest | Passed, 4 tests |
| Frontend `npm run build` | Passed |
| Frontend `npm audit --audit-level=high` | 0 vulnerabilities |
| Compose dev stack `up --wait` | 8 services healthy, migration exit 0 (with local uv override) |
| `python -m argus.smoke` | Passed |
| Playwright | Not run by Agent 02 (browser download blocked); Agent 01 reported 3 passing |

The tests are meaningful: they exercise real HTTP behaviour, error sanitisation and signature validation with generated keys. Gaps: no PostgreSQL integration tests, the real `Dependencies` readiness implementation is untested, negative auth cases are incomplete, and CI has never run on GitHub (REV-TESTING-001, -002, REV-DEVSECOPS-001).

## 13. Licensing assessment

All Python runtime dependencies are permissive or LGPL-3.0 (psycopg); all compatible with AGPL-3.0-only distribution. Frontend runtime dependencies are MIT plus Apache-2.0 (swagger-ui-dist), both one-way compatible with AGPL-3.0. Redis 8 is offered under RSALv2, SSPLv1 or AGPLv3; ARGUS must record the AGPLv3 election or use a BSD-licensed alternative (REV-LICENSING-002). The planned Apache-2.0 SDK carve-out inside an AGPL repository has no contribution terms (DCO or CLA) that make contributions available under both licences (REV-LICENSING-001). That needs specialist review before external contributions are accepted. Scanner engine and feed licensing is already flagged correctly in `THIRD_PARTY_NOTICES.md`. No legal conclusions are drawn here.

## 14. Operational readiness assessment

Not production-ready, and the documentation says so. Missing: backup and restore tooling and a tested procedure, secret rotation procedure with commands, upgrade and rollback procedure, image release process, metrics beyond a blackbox readiness probe, alerting and log shipping. Installation documentation is concise and accurate for a concept. An administrator unfamiliar with the project could start the development stack from the README alone; I did.

## 15. Detailed findings

### REV-DATABASE-001

**Title:** Runtime database role cannot access objects created by migrations
**Severity:** HIGH · **Category:** DATABASE · **Status:** OPEN
**Affected components:** PostgreSQL bootstrap, Alembic migrations, API
**Affected files:** `deployment/postgres/bootstrap.sql:7-13`, `apps/backend/migrations/versions/0001_platform.py`, `docs/architecture/platform.md`
**Description:** `argus_migrator` owns every object it creates. `argus` only has `CONNECT` and `USAGE`. There are no default privileges and no mechanism that ensures migrations grant access, so every new table is invisible to the API.
**Evidence:** At runtime, a table created by `argus_migrator` returned `ERROR: permission denied for table probe_grants` for `argus`. `SELECT * FROM alembic_version` as `argus` also failed.
**Impact:** The first domain migration breaks the API at runtime, and the only fast fix available to a developer is a broad grant, undoing the intended least privilege. The API also cannot check that the schema is at the expected revision.
**Root cause:** Role separation was designed, but the grant path for future objects was left to convention.
**Recommendation:** Keep per-table least-privilege grants, but make them mechanical and tested: a migration helper that grants an explicit privilege set to the runtime role, a migration that grants `SELECT` on `alembic_version`, and an integration test that fails when any application table lacks a runtime grant.
**Implementation approach:** `migrations/grants.py` helper, migration `0002_runtime_grants`, PostgreSQL integration test fixture that applies `bootstrap.sql` verbatim, readiness check for schema head.
**Acceptance criteria:** After `alembic upgrade head`, `argus` can read `alembic_version`; a test fails if a table in `public` lacks a grant to `argus`; the API readiness reports `schema: unavailable` when the database is not at head.
**Dependencies:** REV-TESTING-001. **Complexity:** LOW · **Confidence:** CONFIRMED

### REV-ARCHITECTURE-001

**Title:** Core data model for assets, observations, findings and evidence is undefined
**Severity:** HIGH · **Category:** ARCHITECTURE · **Status:** OPEN
**Affected components:** Entire product roadmap
**Affected files:** `ARCHITECTURE.md`, `docs/architecture/sdk-contracts.md`, `BACKLOG.md` (ARGUS-004)
**Description:** No ADR or schema defines asset identity and correlation, observation provenance, collection-run completeness, the separation of vulnerability definitions from findings and evidence, or the finding lifecycle. ARGUS-004's acceptance criterion is a single sentence.
**Evidence:** Absence in code and docs. Connector, scanner and intelligence contracts all reference "asset IDs" and "normalised records" without defining them.
**Impact:** Without explicit rules, the typical failure modes of exposure platforms appear: IP-based asset merging across NAT/DHCP/VRFs, duplicate findings per source, findings closed by failed or partial scans, and history that cannot be re-interpreted after definitions change. These are data-integrity defects that are very expensive to fix after ingestion begins.
**Root cause:** Phase 0 deliberately deferred domain modelling.
**Recommendation:** Write ADR 0004 before any connector work, and implement the minimal schema plus a deterministic lifecycle engine with tests.
**Implementation approach:** ADR 0004; migration with `collection_run`, `asset`, `asset_identifier` (typed and namespaced, e.g. `ip` scoped by routing domain), `observation`, `vulnerability`, `finding` (unique on asset + component + vulnerability), `finding_evidence` (append-only) and `finding_event`; a pure-Python lifecycle module that only allows absence-based resolution from complete, successful, in-scope collection runs.
**Acceptance criteria:** ADR accepted; schema migrates on PostgreSQL; tests prove that a failed, partial or out-of-scope run cannot resolve a finding, that two sources reporting one vulnerability yield one finding with two evidence records, and that an IP address alone never merges two assets.
**Dependencies:** REV-DATABASE-001. **Complexity:** HIGH · **Confidence:** CONFIRMED

### REV-SECURITY-010

**Title:** No outbound connection policy; API has unrestricted egress
**Severity:** HIGH · **Category:** SECURITY · **Status:** OPEN
**Affected components:** API container networking, future connectors, AI providers, JWKS client
**Affected files:** `compose.yml:80,189-192`, `docs/security/threat-model.md`
**Description:** The API is attached to `edge`, which is not internal, so it can reach any address the host can, including cloud metadata endpoints and internal management networks. There is no shared code to validate destination URLs, resolve and pin addresses, block private, link-local or loopback ranges unless explicitly allowed, or refuse redirects.
**Evidence:** `networks: [edge, data]` for `argus-backend`; `edge` lacks `internal: true`. No egress module exists. The threat model lists allowlists and DNS checks as "planned".
**Impact:** Today only an administrator-set JWKS URL is fetched, so exploitability is low. Phase 1 introduces administrator-configurable connector base URLs and Phase 7 AI endpoints. Without a central guard each connector will reimplement validation, and a compromised or careless configuration becomes SSRF into management networks.
**Root cause:** Egress control was deferred to a later phase.
**Recommendation:** Provide a single outbound policy module now, require all outbound HTTP to use it, and document network-level egress restrictions for deployments.
**Implementation approach:** `argus.egress` with a `EgressPolicy` (allowed schemes, ports, CIDR allow and deny lists, private-range default deny, metadata-range hard deny), DNS resolution with every resolved address validated, and redirects disabled. Unit tests with synthetic resolvers.
**Acceptance criteria:** Tests prove that loopback, link-local (including 169.254.169.254), unique-local and RFC 1918 destinations are rejected by default, are permitted only by an explicit CIDR allow entry, that metadata ranges are always rejected, that a hostname resolving to any disallowed address is rejected, and that userinfo and non-HTTPS schemes are rejected.
**Dependencies:** None. **Complexity:** MEDIUM · **Confidence:** CONFIRMED (absence); exploitability REQUIRES VALIDATION once connectors exist

### REV-SECURITY-001

**Title:** Public readiness route amplifies each request into new dependency connections
**Severity:** MEDIUM · **Category:** SECURITY · **Status:** OPEN
**Affected files:** `apps/backend/argus/service.py:36-46`, `apps/backend/argus/api.py:102-128`
**Description:** `/api/v1/ready` is unauthenticated. Each call runs three probes in a new thread pool. The broker probe opens a new AMQP connection every time.
**Evidence:** 400 requests at 100 concurrency produced 423 "accepting AMQP connection" broker log lines within one minute. p95 latency 1.0 s on an idle stack.
**Impact:** An unauthenticated client can generate sustained connection churn on RabbitMQ and consume the API thread pool and DB pool (4 connections, no overflow), degrading the service for everyone. Monitoring and the frontend poll the same route.
**Root cause:** No result caching or request coalescing.
**Recommendation:** Cache the readiness result for a short TTL and coalesce concurrent probes (single flight). Add gateway rate limiting (REV-SECURITY-002).
**Acceptance criteria:** A unit test proves that N concurrent and repeated calls within the TTL execute each dependency probe once; runtime re-test shows AMQP connections bounded by request window rather than request count.
**Dependencies:** None. **Complexity:** LOW · **Confidence:** CONFIRMED

### REV-SECURITY-002

**Title:** Gateway lacks CSP, Permissions-Policy, rate limiting and explicit proxy timeouts
**Severity:** MEDIUM · **Category:** SECURITY · **Status:** OPEN
**Affected files:** `deployment/nginx/gateway.conf`
**Description:** Only `nosniff`, `Referrer-Policy` and `X-Frame-Options` are set. No Content-Security-Policy, no Permissions-Policy, no `frame-ancestors`, no request rate limits, default proxy timeouts, no explicit body size limit for the API. HSTS responsibility for the external TLS proxy is not documented.
**Evidence:** Response headers captured at runtime.
**Impact:** No defence-in-depth against XSS in a UI that will render untrusted scanner, connector and AI content. No protection against request floods.
**Recommendation:** Strict CSP for the application, a relaxed CSP scoped to the Swagger route, Permissions-Policy, `limit_req` zones for `/api/`, explicit timeouts and body limits, and document HSTS on the TLS proxy.
**Acceptance criteria:** Runtime responses carry the CSP and Permissions-Policy; the dashboard and Swagger UI still render; a burst above the limit receives 429.
**Dependencies:** None. **Complexity:** LOW · **Confidence:** CONFIRMED

### REV-SECURITY-003

**Title:** JWKS client is created per route and fails slowly and misleadingly when the IdP is unreachable
**Severity:** MEDIUM · **Category:** SECURITY · **Status:** OPEN
**Affected files:** `apps/backend/argus/auth.py:25-60`
**Description:** `require_role` creates a `PyJWKClient` per call site, so each protected route keeps a separate key cache. PyJWT 2.15 serialises lookups under a lock and, with no cached key set, performs a blocking fetch with a 3 s timeout. Connection failures surface as `PyJWTError` and become HTTP 401.
**Evidence:** `auth.py:26-30`; PyJWT `jwks_client.py:263-285`.
**Impact:** During an IdP outage every authenticated request waits up to 3 s under a lock, exhausting the worker thread pool, and clients receive 401 ("your token is bad") instead of 503 ("try later"), which triggers re-login storms and misleads operators.
**Recommendation:** One shared verifier per application, map `PyJWKClientConnectionError` to 503 with `Retry-After`, add tests for expired tokens, wrong issuer, `alg=none`/HS256 confusion and unknown `kid`.
**Acceptance criteria:** Tests show 503 when the JWKS endpoint fails and 401 for each invalid-token variant; a single JWKS client instance exists per app.
**Dependencies:** None. **Complexity:** LOW · **Confidence:** LIKELY

### REV-SECURITY-004

**Title:** Token type and authorised party are not validated
**Severity:** LOW · **Category:** SECURITY · **Status:** OPEN
**Affected files:** `apps/backend/argus/auth.py:51-58`
**Description:** Any RS256 JWT from the issuer with the configured audience is accepted, including ID tokens if a client registration shares the audience. No `typ`, `azp` or scope checks.
**Impact:** Depends on IdP configuration; a misconfigured registration could let an ID token act as an access token.
**Recommendation:** Validate against an actual Entra ID / Keycloak staging tenant (ARGUS-003), then optionally enforce `typ=at+jwt` or `azp` allowlist where the IdP supports it.
**Acceptance criteria:** Documented IdP-specific claim checks with tests.
**Dependencies:** ARGUS-003. **Complexity:** LOW · **Confidence:** REQUIRES VALIDATION

### REV-SECURITY-005

**Title:** All application services use the RabbitMQ administrator account
**Severity:** MEDIUM · **Category:** SECURITY · **Status:** OPEN
**Affected files:** `compose.yml:27-31,138-141`
**Description:** `RABBITMQ_DEFAULT_USER` is created with the `administrator` tag and full permissions; the API, worker and scheduler share it.
**Evidence:** `rabbitmqctl list_users` → `argus [administrator]`.
**Impact:** Compromise of any Python process grants full broker administration (user creation, policy changes, reading all queues). Future scanner and collector workers would share it.
**Recommendation:** Provision a bootstrap administrator separate from per-component application users with vhost-scoped permissions and no tags, via a definitions file or init job.
**Acceptance criteria:** Application users have no tags and only the permissions required on vhost `argus`; the smoke test still passes.
**Dependencies:** Secret generation changes (new `.env` keys, migration note for existing installs). **Complexity:** MEDIUM · **Confidence:** CONFIRMED

### REV-SECURITY-006

**Title:** Redis is unauthenticated and uses an eviction policy unsafe for coordination state
**Severity:** LOW · **Category:** SECURITY · **Status:** OPEN
**Affected files:** `compose.yml:149-157`
**Description:** Any container on `data` can read and write Redis as `default`. `allkeys-lru` may silently evict any key, including future locks or idempotency markers.
**Evidence:** `ACL WHOAMI` → `default`; `maxmemory-policy allkeys-lru`.
**Impact:** Low today (heartbeat only). Silent eviction of locks would cause duplicate job execution later.
**Recommendation:** Use `noeviction` now so memory pressure fails loudly; add ACL users per component when Redis carries more than disposable state.
**Acceptance criteria:** Compose sets `noeviction`; heartbeat and smoke still pass.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-SECURITY-007

**Title:** Development Vite server is reachable through the gateway with host checking defeated
**Severity:** LOW · **Category:** SECURITY · **Status:** OPEN
**Affected files:** `deployment/nginx/gateway.conf:41-47`, `compose.dev.yml`
**Description:** The gateway rewrites `Host` to `localhost`, bypassing Vite's host allowlist. Source files (`/src/api.ts`) and files under `/app` via `/@fs/` are served.
**Evidence:** `GET /src/api.ts` → 200; `/@fs/app/package.json` returned content; `/@fs/etc/passwd` → 403.
**Impact:** Development only and loopback-bound by default. If an operator sets `ARGUS_BIND_ADDRESS=0.0.0.0` with the dev overlay, source and dev tooling are exposed to the network.
**Recommendation:** Refuse non-loopback binding with the dev overlay, or document it prominently.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-SECURITY-008

**Title:** OpenAPI documentation and dependency readiness detail are public
**Severity:** INFORMATIONAL · **Category:** SECURITY · **Status:** OPEN
**Affected files:** `apps/backend/argus/api.py:109-128`
**Description:** Acceptable for an internal deployment; becomes reconnaissance data when the gateway is exposed more widely.
**Recommendation:** Add a setting to require authentication for docs and reduce public readiness to a status code once an authenticated status route is used by the UI.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-SECURITY-009

**Title:** No audit logging, and request logs omit route, principal and timestamp
**Severity:** MEDIUM · **Category:** SECURITY · **Status:** OPEN
**Affected files:** `apps/backend/argus/api.py:67-100`
**Description:** Request logs contain method, status and duration only. There is no audit trail of who accessed what. Logs lack timestamps (Uvicorn default formatter).
**Evidence:** Runtime log: `INFO: {"event": "http_request", "request_id": ..., "method": "GET", "status": 200, "duration_ms": 6.7}`.
**Impact:** Security-relevant actions cannot be reconstructed. Must exist before any write endpoint or sensitive read (findings, firewall policy) ships.
**Recommendation:** Structured JSON logging with timestamp and route template; an append-only `audit_event` table written in the same transaction as state changes.
**Acceptance criteria:** Tests assert route template and timestamp in logs and that audited operations write an audit record atomically.
**Dependencies:** REV-ARCHITECTURE-001. **Complexity:** MEDIUM · **Confidence:** CONFIRMED

### REV-ARCHITECTURE-002

**Title:** Background job semantics are undefined
**Severity:** MEDIUM · **Category:** ARCHITECTURE · **Status:** OPEN
**Affected files:** `apps/backend/argus/jobs.py`
**Description:** No time limits, no late acknowledgement, no retry policy, no idempotency keys, prefetch default, `rpc://` result backend (non-durable). Fine for a heartbeat; unsafe for ingestion and scan processing.
**Recommendation:** Define an internal job contract (ADR) with idempotency keys stored in PostgreSQL, `acks_late`, `task_reject_on_worker_lost`, soft and hard time limits, prefetch 1 for long tasks, and per-queue routing. Write tasks against that contract.
**Complexity:** MEDIUM · **Confidence:** CONFIRMED

### REV-ARCHITECTURE-003

**Title:** Container health check for the API conflates liveness and readiness
**Severity:** LOW · **Category:** ARCHITECTURE · **Status:** OPEN
**Affected files:** `compose.yml:88-90`, `apps/backend/argus/probe.py`
**Description:** The API container is marked unhealthy whenever Redis, RabbitMQ or PostgreSQL is unavailable, even though the process is fine. With orchestrators that restart unhealthy containers this causes restart loops during dependency outages.
**Recommendation:** Use `/health` for the container health check and keep `/ready` for traffic and monitoring decisions. Keep startup ordering on the migration job.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-ARCHITECTURE-004

**Title:** pgvector is a hard dependency of the core schema
**Severity:** INFORMATIONAL · **Category:** ARCHITECTURE · **Status:** OPEN
**Affected files:** `deployment/postgres/bootstrap.sql:6`, `migrations/versions/0001_platform.py:13`
**Description:** The core requires the pgvector image even though AI and RAG are optional. That forces the pgvector image (with its reported critical `gosu` finding) on every deployment and blocks managed PostgreSQL offerings without the extension.
**Recommendation:** Keep for now (low cost), but move vector tables into a dedicated `knowledge` schema created by an optional migration branch when Copilot arrives; do not reference `vector` from core tables.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-DATABASE-002

**Title:** No migration testing against PostgreSQL
**Severity:** MEDIUM · **Category:** DATABASE · **Status:** OPEN
**Affected files:** `.github/workflows/ci.yml:29`, `apps/backend/tests/`
**Description:** CI checks offline SQL generation only; the Compose job checks the head revision. No test runs upgrade, downgrade and re-upgrade, or inspects grants and constraints.
**Recommendation:** PostgreSQL integration fixture that applies `bootstrap.sql`, then upgrade → downgrade → upgrade, plus grant assertions. Run in CI with a service container.
**Dependencies:** REV-DATABASE-001. **Complexity:** LOW · **Confidence:** CONFIRMED

### REV-DATABASE-003

**Title:** Global 1.5 s statement timeout on the API engine
**Severity:** LOW · **Category:** DATABASE · **Status:** OPEN
**Affected files:** `apps/backend/argus/service.py:22`
**Description:** Correct for probes; will break legitimate reporting and list queries once data exists.
**Recommendation:** Make it configurable and per-use (probe engine vs request engine), with `SET LOCAL` for long operations.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-INFRASTRUCTURE-001

**Title:** Backend image is single-stage, ships uv and depends on ghcr.io at build time
**Severity:** MEDIUM · **Category:** INFRASTRUCTURE · **Status:** OPEN
**Affected files:** `apps/backend/Dockerfile`
**Description:** The runtime image contains the uv package manager, enlarging the attack surface and image. The build fails in environments that block `ghcr.io`; this happened in this review.
**Recommendation:** Multi-stage build: a builder stage with uv creates `/app/.venv`; the runtime stage copies only the venv and application.
**Acceptance criteria:** Runtime image has no `uv` binary; Compose stack healthy; smoke passes.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-INFRASTRUCTURE-002

**Title:** Production deploys build from source on the target host
**Severity:** LOW · **Category:** INFRASTRUCTURE · **Status:** OPEN
**Affected files:** `docs/installation/ubuntu.md`, `compose.prod.yml`
**Description:** `up --build` on the production host means unscanned, unsigned, non-reproducible artifacts in production.
**Recommendation:** Release pipeline publishing digest-pinned, scanned and signed images with SBOM and provenance attestations; production overlay references digests.
**Complexity:** MEDIUM · **Confidence:** CONFIRMED

### REV-INFRASTRUCTURE-003

**Title:** Base image vulnerabilities reported by Agent 01 remain open
**Severity:** MEDIUM · **Category:** INFRASTRUCTURE · **Status:** OPEN
**Affected files:** `compose.yml`, Dockerfiles
**Description:** Agent 01 reported a critical `CVE-2025-68121` in `gosu` inside the pgvector image and numerous highs. Already tracked as ARGUS-014.
**Recommendation:** Keep with Agent 01 (ARGUS-014). Note that `gosu` runs only during container start, which lowers exploitability; document a risk acceptance if no patched image exists.
**Complexity:** MEDIUM · **Confidence:** REQUIRES VALIDATION (Trivy could not be run in this environment)

### REV-INFRASTRUCTURE-004

**Title:** No process count limits
**Severity:** LOW · **Category:** INFRASTRUCTURE · **Status:** OPEN
**Affected files:** `compose.yml`
**Description:** `pids_limit` is unset; a fork bomb or runaway worker can exhaust host PIDs.
**Recommendation:** Add `pids_limit` to the shared anchors and data services.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-TESTING-001

**Title:** Real dependency checks and database behaviour are untested
**Severity:** MEDIUM · **Category:** TESTING · **Status:** OPEN
**Affected files:** `apps/backend/argus/service.py`, `apps/backend/tests/`
**Description:** All API tests replace `Dependencies` with a `Mock`. The real probe code and anything database-related are only covered by the manual or CI Compose run.
**Recommendation:** Opt-in integration tests (`ARGUS_TEST_DATABASE_ADMIN_URL`) for PostgreSQL that run in CI with a service container; unit tests for readiness caching.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-TESTING-002

**Title:** Authentication negative cases are incomplete
**Severity:** LOW · **Category:** TESTING · **Status:** OPEN
**Affected files:** `apps/backend/tests/test_api.py`
**Description:** No tests for expired tokens, wrong issuer, unsigned or HS256 tokens, unknown `kid`, non-list `roles`, or JWKS outage.
**Recommendation:** Add them (see REV-SECURITY-003).
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-DEVSECOPS-001

**Title:** CI and supply-chain workflows have never run; work existed only locally
**Severity:** MEDIUM · **Category:** DEVSECOPS · **Status:** OPEN
**Description:** GitHub `main` contained only the initial commit; Agent 01's work was unpushed, so no workflow has executed, branch protection cannot be configured meaningfully and the work was at risk of loss.
**Recommendation:** Publish branches, open a PR to `main`, require the `Quality checks` and `Software supply chain` jobs, enable private vulnerability reporting and secret scanning push protection.
**Acceptance criteria:** Workflows pass on GitHub; branch protection documented.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-DEVSECOPS-002

**Title:** No semantic SAST or artifact signing
**Severity:** LOW · **Category:** DEVSECOPS · **Status:** OPEN
**Description:** Ruff `S` rules cover basic Bandit checks. No CodeQL or equivalent dataflow analysis, no image signing or provenance attestation.
**Recommendation:** Add CodeQL for Python and TypeScript (free for public repos; check availability for private), and keyless signing in a release workflow.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-LICENSING-001

**Title:** Dual-licence SDK plan lacks contribution terms
**Severity:** MEDIUM · **Category:** LICENSING · **Status:** OPEN
**Affected files:** `REUSE.toml`, `THIRD_PARTY_NOTICES.md`, `CONTRIBUTING.md`
**Description:** `packages/*-sdk` are to be Apache-2.0 inside an AGPL repository. Without a DCO or CLA defining the licence of each contribution per path, contributors could submit AGPL-derived code into Apache paths, and relicensing later requires every contributor's consent.
**Recommendation:** Specialist review; then adopt a DCO with path-based inbound=outbound licensing stated in `CONTRIBUTING.md`, and keep SDK code free of imports from AGPL modules (enforced by an import-linter check when the packages exist).
**Complexity:** LOW · **Confidence:** REQUIRES VALIDATION (legal)

### REV-LICENSING-002

**Title:** Redis 8 licence election is not recorded
**Severity:** LOW · **Category:** LICENSING · **Status:** OPEN
**Affected files:** `THIRD_PARTY_NOTICES.md`, `compose.yml:150`
**Description:** Redis 8.x is available under RSALv2, SSPLv1 or AGPLv3. ARGUS only uses it as a separate service, but redistribution of images or appliances needs a documented election, or a BSD-licensed drop-in such as Valkey.
**Recommendation:** Record the AGPLv3 election or evaluate Valkey; given the minimal Redis usage either works.
**Complexity:** LOW · **Confidence:** LIKELY

### REV-OPERATIONS-001

**Title:** No backup, restore, rotation or upgrade tooling
**Severity:** MEDIUM · **Category:** OPERATIONS · **Status:** OPEN
**Affected files:** `docs/architecture/platform.md` (Recovery), `DEVELOPMENT.md`
**Description:** Recovery is a concept paragraph. Secret rotation says "rotate in the running services" without commands. No upgrade or rollback procedure.
**Recommendation:** Scripted `pg_dump` based backup and verified restore into an isolated instance, rotation runbook with exact commands, and upgrade procedure including migration and rollback policy (forward-only migrations with restore as rollback).
**Complexity:** MEDIUM · **Confidence:** CONFIRMED

### REV-OPERATIONS-002

**Title:** Logs are not structured end to end
**Severity:** LOW · **Category:** OPERATIONS · **Status:** OPEN
**Description:** JSON is embedded in Uvicorn's `INFO:` text format without timestamps; worker logs use Celery's text format.
**Recommendation:** Configure a JSON formatter for API and worker with timestamp, level, logger, request ID and route.
**Complexity:** LOW · **Confidence:** CONFIRMED

### REV-INTEGRATION-001

**Title:** Connector contract lacks collection completeness, secret resolution and egress rules
**Severity:** MEDIUM · **Category:** INTEGRATION · **Status:** OPEN
**Affected files:** `docs/architecture/sdk-contracts.md`
**Description:** The contract is directionally right but does not require a collection run to report its scope and completeness (complete, partial, failed), which the core needs to avoid false resolution and false "not present" conclusions. Secret references are named but their resolution boundary is not; outbound policy is not referenced.
**Recommendation:** Extend the contract with the collection-run model from ADR 0004 and the egress policy from REV-SECURITY-010.
**Dependencies:** REV-ARCHITECTURE-001, REV-SECURITY-010. **Complexity:** LOW · **Confidence:** CONFIRMED

### REV-SCANNING-001

**Title:** Scan authorisation is placed only at the scanner deployment boundary
**Severity:** MEDIUM · **Category:** SCANNING · **Status:** OPEN
**Affected files:** `docs/architecture/sdk-contracts.md` (Scanner SDK)
**Description:** Target authorisation, exclusions and windows "belong at the deployment boundary". The core should also refuse to issue scan jobs outside an authorised scope, so a single misconfigured node cannot be told to scan anything.
**Recommendation:** Enforce scope twice: the core validates jobs against an authorised-scope model before dispatch; nodes validate again against their local allowlist. Scanner parameters are typed profiles, never free-form arguments.
**Complexity:** MEDIUM · **Confidence:** CONFIRMED (design)

### REV-INTELLIGENCE-001

**Title:** Version matching semantics are unspecified
**Severity:** INFORMATIONAL · **Category:** INTELLIGENCE · **Status:** OPEN
**Description:** ARGUS-006 mentions version matching without defining comparators. Generic semver comparison produces false results for vendor firmware (FortiOS builds, Check Point Jumbo Hotfix takes, NetScaler build numbers) and distribution backports.
**Recommendation:** Matching returns `affected`, `not_affected` or `indeterminate` with a reason; comparators are per ecosystem (OSV ecosystems, distribution package versions, vendor-specific firmware schemes); unknown schemes yield `indeterminate`, never `not_affected`.
**Complexity:** HIGH · **Confidence:** CONFIRMED (design)

### REV-EXPOSURE-001

**Title:** Reachability states are not defined
**Severity:** INFORMATIONAL · **Category:** EXPOSURE · **Status:** OPEN
**Description:** ARGUS-009 requires "permitted and denied" connectivity only. The model must also represent conditional and indeterminate reachability and distinguish configured from verified paths.
**Recommendation:** Define `configured`, `verified`, `conditional`, `blocked`, `indeterminate` with evidence references to rule, NAT and route objects; incomplete policy models yield `indeterminate`.
**Complexity:** HIGH · **Confidence:** CONFIRMED (design)

### REV-AI-001

**Title:** AI provider contract lacks locality, fallback and data classification rules
**Severity:** MEDIUM · **Category:** AI · **Status:** OPEN
**Affected files:** `docs/architecture/sdk-contracts.md` (AI provider SDK)
**Description:** The contract treats Ollama and OpenAI-compatible endpoints identically. It does not require declaring whether a provider instance is local or external (Ollama can proxy cloud models), forbids no fallback between them, and does not bind data classifications to allowed providers.
**Recommendation:** Provider instances declare `locality` (verified by egress policy), workflows declare the maximum data classification they send, and the router never falls back across localities. AI output is stored in separate, attributed tables with no write path to findings or risk.
**Complexity:** MEDIUM · **Confidence:** CONFIRMED (design)

### REV-FRONTEND-001

**Title:** No user authentication flow in the UI
**Severity:** INFORMATIONAL · **Category:** FRONTEND · **Status:** OPEN
**Description:** The UI only calls public routes. Every future module view needs OIDC Authorization Code with PKCE and token handling.
**Recommendation:** Implement with the first authenticated view; prefer a backend-for-frontend session cookie over browser-held tokens to keep tokens out of JavaScript reach.
**Complexity:** MEDIUM · **Confidence:** CONFIRMED

### REV-FUNCTIONALITY-001

**Title:** `/integrations/types` is a public placeholder
**Severity:** INFORMATIONAL · **Category:** FUNCTIONALITY · **Status:** OPEN
**Description:** Documented as an empty registry. Harmless; it should become authenticated when it returns data.
**Complexity:** LOW · **Confidence:** CONFIRMED

## 16. Recommended remediation order

1. REV-DATABASE-001, REV-DATABASE-002, REV-TESTING-001 (data integrity foundation)
2. REV-SECURITY-001, REV-SECURITY-002, REV-SECURITY-003, REV-TESTING-002 (public-surface hardening)
3. REV-SECURITY-010 (egress guard before any connector)
4. REV-ARCHITECTURE-001 (ADR 0004 and minimal schema with lifecycle engine)
5. REV-INFRASTRUCTURE-001, REV-SECURITY-006, REV-ARCHITECTURE-003, REV-INFRASTRUCTURE-004 (container hygiene)
6. REV-DEVSECOPS-001 (publish, run CI, protect `main`)
7. REV-SECURITY-005, REV-SECURITY-009, REV-OPERATIONS-002 (least privilege broker, audit and logging)
8. REV-ARCHITECTURE-002, REV-INTEGRATION-001, REV-SCANNING-001, REV-AI-001 (contracts before Phase 1 code)
9. REV-OPERATIONS-001, REV-INFRASTRUCTURE-002/-003, REV-LICENSING-001/-002, remaining LOW and INFORMATIONAL items

See `docs/reviews/agent-02-remediation-plan.md`.

## 17. Proposed architectural improvements

- ADR 0004: core data model, provenance and finding lifecycle (asset identifiers scoped by namespace, collection runs with completeness, append-only evidence, deterministic lifecycle).
- ADR 0003: outbound connection policy (single egress module, network-level egress restrictions, provider locality).
- Internal job contract independent of Celery (idempotency in PostgreSQL).
- Separate `knowledge` schema for vector data, created only when Copilot is enabled.
- Backend-for-frontend session handling for the UI.

## 18. Proposed new functionality

- Readiness check for database schema revision (prevents serving against an unmigrated schema).
- Synthetic fixture importer for normalised observations, so Phase 1 correlation and lifecycle can be exercised before real connectors exist.
- Authorised scan scope registry (CIDR + routing domain + owner + window), enforced at dispatch.
- Data-quality view: last complete collection per source and per asset, so analysts see coverage gaps rather than false "clean" states.

## 19. Known limitations

- The backend image was built with a local override for uv (see section 5).
- Trivy image scans and Playwright browser tests were not re-run in this environment.
- Vendor API capabilities for planned integrations were not researched in this review; that belongs to the respective connector tasks and must use official documentation.
- Load numbers come from an idle single-host container and are indicative only.

## 20. Outstanding validation requirements

- OIDC with a real staging tenant (REV-SECURITY-004, ARGUS-003).
- Image vulnerability re-scan (REV-INFRASTRUCTURE-003, ARGUS-014).
- First GitHub-hosted CI run (REV-DEVSECOPS-001).
- Legal review of the dual-licence contribution model (REV-LICENSING-001).

## 21. Conclusion

Agent 01 delivered a careful, honest Phase 0. The platform shell is secure by default in most respects and its documentation reflects reality. The project's real risks lie ahead: the database grant model, the absence of an egress policy and, above all, the undefined core data model would each cause expensive defects once real data flows. Those three items should be resolved before Phase 1 connector work begins, and I am starting on them now in the order above.
