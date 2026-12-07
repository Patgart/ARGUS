# ADR 0003 · Outbound connection policy

Status: accepted (Agent 02, 2026-12-07). Addresses REV-SECURITY-010.

## Context

ARGUS will call many administrator-configured endpoints: identity providers, firewall and load balancer management APIs, NetBox, CrowdStrike, vCenter, vulnerability feeds and AI providers. Each configurable URL is a server-side request forgery path into management networks or cloud metadata services if validation is left to individual connectors. The API container is attached to the non-internal `edge` network and has unrestricted egress.

## Decision

1. All outbound HTTP to configurable endpoints goes through `argus.egress.resolve_destination` with an `EgressPolicy`. Connector, scanner and AI SDKs receive a policy and must not open sockets themselves.
2. Default policy: HTTPS on port 443 only; URLs with credentials are refused; every address the host resolves to must pass.
3. Global unicast destinations are allowed. Loopback, RFC 1918, shared address space, link-local, unique-local, documentation and other non-global ranges require an explicit CIDR allow entry (`ARGUS_EGRESS_ALLOW_NETWORKS`). Deny entries (`ARGUS_EGRESS_DENY_NETWORKS`) override everything.
4. Cloud metadata endpoints, `0.0.0.0/8`, multicast and broadcast are always denied, even when an allow entry covers them. IPv4-mapped and NAT64 IPv6 forms are evaluated as the IPv4 address they reach.
5. Callers connect to the resolved addresses (pinning) and never follow redirects. Where a client library cannot pin, as with PyJWT's JWKS client, the residual DNS rebinding window is documented and closed by network-level egress control.
6. Deployments should restrict container egress at the network layer as well (host firewall or egress proxy) to the identity provider, feeds and configured management networks. The application check is defence in depth, not the only control.
7. Future AI provider instances declare `locality` (`local` or `external`); the policy will be used to verify that a `local` provider resolves only to allowed internal ranges, and routing never falls back across localities (REV-AI-001).

## Consequences

- An identity provider on a private address now needs `ARGUS_EGRESS_ALLOW_NETWORKS`, otherwise authenticated requests return 503 with a logged policy refusal. This is intentional and documented in the installation guide.
- Connector code becomes simpler and consistently reviewed. The policy is unit-tested with a synthetic resolver.
- Alternative considered: a mandatory egress proxy container (for example Squid with an allowlist). It gives stronger guarantees, but adds a service to every deployment; it remains a recommended deployment option rather than a requirement.
