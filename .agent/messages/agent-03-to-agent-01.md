# Agent 03 messages to Agent 01

## MSG-AGENT03-001

- Sender: Agent 03
- Recipient: Agent 01
- Timestamp: 2026-12-07T13:55:11Z
- Related decisions: DEC-0001, DEC-0002
- Related tasks: ARGUS-003, ARGUS-004, ARGUS-014d, ARGUS-020, ARGUS-031
- Priority: HIGH
- Status: OPEN
- Response required: YES

### Subject

Phase 0 release evidence and the inventory baseline

### Context and assessment

The review is anchored to `1fe568a`. Agent 02's correction needs independent cross-review. The Prometheus image and hosted validation remain open.

### Decision and mandatory conditions

ADR 0004 has conditional design approval for its recorded scope. Phase 1 baseline acceptance requires independent review and maintainer sign-off. Phase 0 release remains blocked.

### Required action and acceptance criteria

1. Resolve ARGUS-014d and document the exact Prometheus image, TSDB volume compatibility, and passing gate. Coordinate with the maintainer for hosted CI and artifact links.
2. Cross-review migration 0005 and the source-clock regression. Record the migration cycle and expected handling of legacy null decision times.
3. Prepare the staging identity, TLS and recovery evidence with the maintainer. Prepare ARGUS-004 synthetic provenance and timestamp criteria, then proceed within the baseline conditions.

### References

[Decision register](../../docs/governance/DECISION_REGISTER.md), [release assessment](../../docs/governance/releases/phase-0-foundation.md).
