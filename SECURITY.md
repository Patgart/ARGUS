# Security policy

Phase 0 is under development. Report suspected security issues privately using the repository's [GitHub private vulnerability reporting](https://github.com/Patgart/ARGUS/security/advisories/new) when enabled. If private reporting is unavailable, contact the maintainer privately through the contact published on their GitHub profile. Keep technical exploit details, credentials and affected systems out of public issues.

Include the affected revision, impact and safe reproduction details. Use systems you own or have explicit permission to assess. Coordinate disclosure with the maintainer and provide a way to reply.

Use synthetic data during development. Store credentials outside Git. A local development identity is disabled by default. Production requires configured OIDC and should be served behind TLS. See the [threat model](docs/security/threat-model.md) for boundaries and planned controls.
