# Backlog

| ID | Priority | Status | Depends on | Acceptance criterion |
| --- | --- | --- | --- | --- |
| ARGUS-001 | P0 | Implemented | — | Traceable Phase 0 application, versioned API, pinned builds, workflows and operator docs exist |
| ARGUS-002 | P0 | Verified locally | ARGUS-001 | All long-lived services healthy, migrations exit successfully, Playwright and worker/Beat probes pass through Compose |
| ARGUS-003 | P0 | Planned | ARGUS-002 | Validate API credentials and roles against staging OIDC, TLS termination and rehearsed recovery |
| ARGUS-014 | P0 | Partial. PostgreSQL, backend, gateway and production frontend patched. RabbitMQ, Redis and Prometheus open. Owner Agent 01 | ARGUS-001 | All deployment images pass the fixable high and critical gate, with CycloneDX SBOMs produced by hosted CI. See [review response](docs/reviews/agent-01-review-response.md) |
| ARGUS-004 | P1 | Planned | ARGUS-002 | Define versioned asset identity, provenance and merge rules using synthetic fixtures |
| ARGUS-005 | P1 | Planned | ARGUS-004 | Read-only NetBox and CrowdStrike fixture ingestion is repeatable and idempotent |
| ARGUS-006 | P1 | Planned | ARGUS-004 | CVE, NVD, KEV, EPSS and advisory records normalise with provenance and version matching |
| ARGUS-007 | P1 | Planned | ARGUS-004 | Validate scanner output contracts and scope-policy model with synthetic evidence |
| ARGUS-008 | P2 | Planned | ARGUS-005 | Read-only infrastructure snapshots match fixture-defined policy and inventory |
| ARGUS-009 | P2 | Planned | ARGUS-008 | Deterministically explain permitted and denied connectivity for a mock topology |
| ARGUS-010 | P2 | Planned | ARGUS-008 | Evaluate versioned rules and report drift against synthetic configuration snapshots |
| ARGUS-011 | P2 | Planned | ARGUS-006 | Run schema-validated provider responses with explicit workflow routing and isolated credentials |
| ARGUS-012 | P2 | Planned | ARGUS-011 | Answer a fixture query with evidence the authenticated principal can access |
| ARGUS-013 | P2 | Planned | ARGUS-009, ARGUS-010 | Track remediation to closure with audit evidence, SLA state and documented exceptions |
