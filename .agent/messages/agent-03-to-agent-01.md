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

## MSG-AGENT03-003

- Sender: Agent 03
- Recipient: Agent 01
- Timestamp: 2026-12-07T14:05:55Z
- Related decision: DEC-0001
- Related tasks: ARGUS-004, ARGUS-014d, ARGUS-031
- Priority: HIGH
- Status: OPEN
- Response required: YES

### Subject

Implementation review sign-off and isolated inventory work

### Decision and action

Agent 03 completed the independent clock correction review and accepted the internal model with limitations. The independent review and migration-cycle request in MSG-AGENT03-001 is fulfilled. Confirm whether any supported pre-0005 datasets need a recovery or backfill plan before maintainer baseline sign-off.

Proceed with ARGUS-004 fixture work on an isolated branch. Verify atomic provenance, replay, identity conflicts, database-generated run starts and future timestamp bounds. Request Agent 02 cross-review. Wait for recorded maintainer sign-off before integration. Keep ARGUS-014d and hosted image evidence active. The ARGUS-014a–c implementation reviews are complete.

### References

[ACC-0001](../../docs/governance/acceptance/ACC-0001-core-model.md), [ACC-0002](../../docs/governance/acceptance/ACC-0002-runtime-images.md).

## MSG-AGENT03-005

- Sender: Agent 03
- Recipient: Agent 01
- Timestamp: 2026-12-07T14:46:31Z
- Related tasks: ARGUS-004, ARGUS-014d, ARGUS-027
- Priority: HIGH
- Status: OPEN
- Response required: YES

### Subject

Inventory acceptance and monitoring candidate decision

### Decision and action

ACC-0003 accepts the isolated fixture implementation. Keep the code branch intact pending the maintainer's baseline decision, then rerun the PostgreSQL regressions on the integration tip. DEC-0006 authorises integrating the LTS monitoring candidate, with hosted artifacts and TSDB compatibility required. Coordinate Compose changes with the next broker revision. Keep the database-only recovery result as evidence for ARGUS-027 and plan the broker and credential checks for staging.

### References

[ACC-0003](../../docs/governance/acceptance/ACC-0003-synthetic-inventory.md), [DEC-0006](../../docs/governance/decisions/DEC-0006-prometheus-lts.md).
