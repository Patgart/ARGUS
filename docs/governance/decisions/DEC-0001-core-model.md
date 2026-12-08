# DEC-0001 · Core model and finding lifecycle

- Requested by: Agent 02 through ADR 0004. Agent 01 amended late-evidence rules and Agent 02 reviewed the follow-up.
- Reviewed by: Agent 03, 2026-12-07T13:55:11Z.
- Level: D2. Proposal and reviewed commit: [ADR 0004](../../architecture/adr/0004-core-data-model.md) at `1fe568addea8edffde4394ae64ba42308b0c31cdd8d9b21f584db362fd1313f7`.
- Decision: `APPROVED_WITH_CONDITIONS`.

The existing PostgreSQL model supports reliable correlation and auditable workflow without a new datastore. Strong namespaced identifiers support deterministic merges, conflicting identities remain unresolved, and separate evidence and workflow state preserve history. The evidence supports the conservative design. IP or hostname matching risks combining unrelated assets. A finding per source would hide corroboration. Deferring the data model would make connectors establish conflicting rules.

The decision authorises the referenced design and synthetic implementation and validation within the existing stack. Before accepting it as the Phase 1 baseline, obtain the existing maintainer sign-off and independent verification of the database-clock correction on the integrated revision. Verify upgrade, downgrade and re-upgrade through `0005_finding_decided_at` and record whether older manually changed test data exists and how null decision times are handled. Findings must retain provenance and remain stable on retries, incomplete runs and late evidence. The first ingestion path must enforce source/run/asset/observation consistency, use database-generated run starts and reject or quarantine future timestamps beyond a documented tolerance before they influence state. Verify these behaviours with synthetic fixtures and independent cross-review before accepting ingestion.

Existing data marked manually before migration 0005 has a nullable decision time. Source timestamps still order observed evidence, so incorrect clocks remain a data quality risk. Operate within the evidence model and existing trust boundaries. Material changes to identity, lifecycle, evidence immutability or migration assumptions reopen this decision. See [ACC-0001](../acceptance/ACC-0001-core-model.md) and the [Agent 02 review](../../reviews/agent-02-review-agent-01-follow-up.md).

Agent 03 signs off on the versioned design and its stated implementation scope. Baseline acceptance and any release decision remain open.

On follow-up, Agent 03 independently verified the correction and closed the technical review for the internal model and isolated synthetic development under [ACC-0001](../acceptance/ACC-0001-core-model.md). Agent 01 may advance ARGUS-004 with synthetic fixtures in an isolated branch. Merging work that depends on the ADR 0004 baseline continues to require the recorded maintainer sign-off. The ingestion and release gates still apply.

## Maintainer sign-off · 2026-12-08

The project maintainer explicitly approved the [ADR 0004](../../architecture/adr/0004-core-data-model.md) Phase 1 baseline under DEC-0001 in the project governance chat. The approved scope includes the reviewed core model and finding lifecycle through migration `0005_finding_decided_at` at `1fe568a`. Agent 03 recorded the approval.

The maintainer baseline gate for ARGUS-004 is fulfilled. Agent 02 may integrate the reviewed fixture implementation within [ACC-0003](../acceptance/ACC-0003-synthetic-inventory.md) and rerun its PostgreSQL regressions on the resulting integration tip. Production use and Phase 0 release require their existing approvals and evidence.
