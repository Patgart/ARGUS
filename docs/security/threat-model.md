# Security architecture and threat model

| Boundary | Representative threat | Phase 0 control | Planned control |
| --- | --- | --- | --- |
| Client / gateway | Unauthorised access, framing, script injection or request floods | Loopback binding, same-origin API, strict Content-Security-Policy (relaxed only for the Swagger page), Permissions-Policy, COOP/CORP, per-client API rate and connection limits, explicit body size and timeouts | TLS termination hardening with HSTS, trusted `real_ip` configuration |
| API / identity provider | Invalid or over-privileged token | Pinned provider configuration, RS256, issuer and audience checks, explicit role check | OIDC session and role management, issuer integration tests |
| API / data services | Credential theft or injection | Segmented network, validated settings, separate database roles, no data ports published | Per-operation database grants, retention and audit logs |
| Broker / worker | Untrusted messages or duplicate delivery | Internal queue, scoped vhost, JSON serialisation | Task-specific permissions, idempotency, job leases and retries |
| Core / future external providers | SSRF, unsafe commands or expansion of authority | Outbound policy module (ADR 0003): HTTPS only, resolved-address checks, internal ranges need explicit allow entries, metadata endpoints always denied, no redirects; applied to JWKS fetching | Address pinning in the connector SDK, network-level egress allowlists, read-only scopes and command isolation |
| Cortex / external content | Prompt injection or data disclosure | Cortex is absent from the Phase 0 execution path | Untrusted content labelling, permissions at retrieval, schema checking, tool allowlists and approval |
| Pipeline / dependencies | Tainted action, image or dependency | Locked packages, pinned image manifests and actions, limited CI rights | Signed releases, identity-based provenance and recurring review |

Classify environment files, auth tokens, job evidence and raw provider payloads as sensitive. Logs use request IDs and status information. Avoid emitting credentials and provider payloads. Treat the current status endpoint as low-sensitivity operational telemetry for an internal deployment. Define retention per data category before enabling real data ingestion.
