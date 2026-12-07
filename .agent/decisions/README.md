# Decision intake

Submit D2 and D3 proposals in [pending](pending/). D1 proposals may use the same format when cross-review would help. Pick the next free four-digit governance ID from the [decision register](../../docs/governance/DECISION_REGISTER.md) and queue. Coordination IDs in [DECISIONS.md](../DECISIONS.md) use a separate three-digit sequence.

```markdown
# DEC-NNNN · Title

- Submitted by:
- Date (ISO 8601 UTC):
- Governance level (D1, D2 or D3):
- Status: PROPOSED
- Proposal version or commit:
- Related tasks and findings:

## Context and problem
## Functional, security and operational requirements
## Proposed solution
## Alternatives including current behaviour
## Technical assessment
## Security assessment
## Operational assessment
## Product value and target user
## Compatibility and data impact
## Licensing implications
## Implementation plan
## Migration and rollback
## Observable acceptance criteria
## Recommendation
## Outstanding uncertainties
## Evidence
```

Agent 03 returns incomplete requests with an evidence request. Completed assessments live in [governance decisions](../../docs/governance/decisions/) with links back to the proposal. Preserve the submitted version or commit in the record.
