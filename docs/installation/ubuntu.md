# Ubuntu deployment concept

Use an Ubuntu LTS release supported by Docker Engine. Install Docker Engine and the Compose plugin from Docker's official repository, then set up a dedicated operator account with restricted access to the Docker daemon. Provision host firewall rules, storage, backups and time synchronisation.

Obtain the release source, review the pinned base image digests, and validate both Compose files. Provision four distinct database and broker passwords in a private environment file supplied at deployment time. Configure the OIDC issuer, audience and JWKS URL. The API checks every outbound destination against the [outbound connection policy](../architecture/adr/0003-outbound-connection-policy.md): if the identity provider resolves to a private address, add its range to `ARGUS_EGRESS_ALLOW_NETWORKS` as a JSON list. Restrict container egress at the host firewall as well. Use an OIDC API registration that issues RS256 access tokens with the `argus.admin` app role. For Microsoft Entra ID use the tenant-specific issuer and keys from its OpenID configuration. Grant the role explicitly and test it with a non-production tenant first.

```sh
docker compose -f compose.yml -f compose.prod.yml config --quiet
docker compose -f compose.yml -f compose.prod.yml up -d --build --wait
docker compose -f compose.yml -f compose.prod.yml exec -T argus-backend python -m argus.smoke
```

Keep the gateway bound to loopback behind a TLS-terminating reverse proxy. The TLS proxy must send `Strict-Transport-Security`. The gateway rate-limits `/api/` per client address (30 requests per second, burst 60, 50 concurrent connections). Behind a proxy all clients share the proxy's address, so configure nginx `real_ip` for the trusted proxy address or adjust the limits in `deployment/nginx/gateway.conf`. The production Content-Security-Policy is in `deployment/nginx/csp.conf`; the development overlay replaces it with `csp.dev.conf` for Vite. Restrict on-box access to port 8080, expose HTTPS to clients, and proxy Web or API paths to the gateway. Use a valid certificate and controlled egress for DNS and the identity provider. Operator-side TLS configuration, identity-provider acceptance, restore testing, performance sizing and operational monitoring remain deployment checks before production use.

[Install Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
