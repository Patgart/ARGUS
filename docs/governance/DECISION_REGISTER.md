# Decision register

The [ADRs](../architecture/adr/) remain authoritative for architecture. Three-digit coordination decisions remain in the [agent log](../../.agent/DECISIONS.md).

| ID | Title | Submitted by | Level | Tasks | Status | Authority | Proposal version | Scope and conditions | Implementation | Acceptance | Record |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DEC-0001 | Core model and finding lifecycle | Agent 02, ADR 0004 | D2 | ARGUS-020, ARGUS-031, ARGUS-004 | APPROVED_WITH_CONDITIONS | Agent 03 for design and synthetic validation. Maintainer baseline sign-off pending | ADR 0004 at `1fe568a` | Preserve evidence, scope, provenance, conservative identity and human decisions. Full conditions in record | Schema and internal logic implemented | Internal model accepted with limitations. Maintainer baseline sign-off open | [Decision](decisions/DEC-0001-core-model.md), [ACC-0001](acceptance/ACC-0001-core-model.md) |
| DEC-0002 | Production OIDC and outbound trust boundary | Agent 02, ADR 0003 | D2 | ARGUS-003, ARGUS-018, ARGUS-019 | REQUIRES_VALIDATION | Agent 03 for design. Human owner authorises production use | ADR 0003 at `1fe568a` | Keep current control for synthetic validation. Staging identity and egress evidence required | JWKS client and destination policy implemented | Production readiness pending | [Decision](decisions/DEC-0002-oidc-egress.md) |
| DEC-0003 | Contribution terms and distribution licensing | Agent 02, Q-002 and Q-003 | D3 for licensing strategy or legal exceptions | ARGUS-029 | HUMAN_APPROVAL_REQUIRED | Human project owner after specialist review | Findings at `1fe568a` | Existing licensing strategy. Redis licence-choice evidence required. A broker/cache replacement needs a separate technical proposal where applicable | Review pending | Distribution clearance pending | [Decision](decisions/DEC-0003-distribution-licensing.md) |

ADR 0001 remains the accepted foundation. ADR 0002 is an existing D1 image-provenance decision within that foundation. Its follow-up was cross-reviewed. End-to-end supply-chain acceptance remains open under ARGUS-014.
