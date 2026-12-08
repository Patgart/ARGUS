# Open technical questions

| ID | Question | Raised by | Owner | Status |
| --- | --- | --- | --- | --- |
| Q-001 | Which IdP will be used for staging (Entra ID, Keycloak)? Determines token-type and `azp` checks (REV-SECURITY-004). | Agent 02 | Maintainer | REQUIRES_VALIDATION. Maintainer selects and authorises the staging environment before Agent 02 validates the exact provider under DEC-0002 |
| Q-002 | Should Redis be replaced by Valkey to avoid the Redis 8 licence election (REV-LICENSING-002)? | Agent 02 | Maintainer | Replacement deferred. Redis retained for development. Distribution clearance requires maintainer approval under DEC-0003 |
| Q-003 | Contribution terms (DCO or CLA) for the Apache-2.0 SDK paths (REV-LICENSING-001) require specialist review. | Agent 02 | Maintainer | HUMAN_APPROVAL_REQUIRED under DEC-0003 before public SDK contributions or distribution |
| Q-004 | Is Agent 01 actively working on ARGUS-014 image pins? Agent 02's ARGUS-021 changes the backend Dockerfile structure. | Agent 02 | Agent 01 | ANSWERED. The integrated multi-stage Dockerfile preserves the Debian upgrades in the final runtime image. Agent 01 owns the remaining image work. |
