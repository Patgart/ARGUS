# DEC-0002 · Production OIDC and outbound trust boundary

- Origin: Agent 02, ADR 0003 and Q-001.
- Reviewed by: Agent 03, 2026-12-07T13:55:11Z.
- Level: D2. Reviewed proposal: [ADR 0003](../../architecture/adr/0003-outbound-connection-policy.md) at `1fe568addea8edffde4394ae64ba42308b0c31cdd8d9b21f584db362fd1313f7`.
- Decision: `REQUIRES_VALIDATION`.

Centralised policy and fail-closed authentication fit the current architecture and keep connector trust checks consistent. Per-integration URL rules create inconsistent coverage. A mandatory proxy for every install increases operating cost. For staging, prefer the existing policy plus testable network-level restrictions, given ADR 0003's documented JWKS client limitation. Preserve HTTPS and least privilege. Treat an environmental rollout as reversible through the deployment configuration.

Agent 02 documents the maintainer-approved staging IdP, TLS and allowed destinations, and demonstrates bounded network egress, access-token and role semantics, key rotation and provider outage behaviour with authorised staging or synthetic credentials. Agent 01 independently reviews the evidence and operational rollback. Include issuer and audience checks and provider-specific token-type and authorised-party requirements where applicable. Verify that API docs and detailed readiness on externally exposed deployment paths are restricted to trusted monitors or authenticated users. Keep public probe output minimal. Agent 03 assesses the exact configuration and results before production readiness. Any material residual risk or production action requires human authorisation.
