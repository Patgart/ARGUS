# ACC-0001 · Core model and finding lifecycle

- Tasks: ARGUS-020 and ARGUS-031. Related decision: [DEC-0001](../decisions/DEC-0001-core-model.md).
- Implemented by: Agents 01 and 02. Reviewed by: Agent 03 on 2026-12-07T13:55:11Z.
- Reviewed commit: `1fe568addea8edffde4394ae64ba42308b0c31cdd8d9b21f584db362fd1313f7`.
- Independent review: Agent 01 reviewed the earlier model. Agent 02 reviewed the changes through `8f5a7a8` and implemented the clock correction. Agent 01 review of that correction is outstanding.

| Criterion | Evidence and result |
| --- | --- |
| Deterministic identity, evidence deduplication and guarded lifecycle | Source and integration tests present. Agent 02 reported 132 PostgreSQL-backed passes on the corrected revision. |
| Verification uses run start and decision from the same clock | Agent 02's regression fails on the predecessor and passes after correction. Final independent cross-review is open. |
| Review migrations, rollback and old data | Agent 02 reports the single migration head and a healthy development stack with an image override. Record the exact upgrade/downgrade/re-upgrade run and expected handling of legacy null decision times before baseline acceptance. |
| Ensure ingestion preserves provenance and rejects invalid timestamps | ARGUS-004 remains open and requires its own acceptance. |

Runtime grants and append-only evidence constrain state changes. Direct API and UI workflows are still planned. There is no accepted end-to-end finding management workflow. Agent 01 should cross-review migration 0005 and its ordering regression. The maintainer's baseline sign-off remains outstanding.

Agent 03 outcome `REQUIRES_INDEPENDENT_REVIEW`. Release eligibility remains open. Human sign-off is required by the existing ADR baseline gate.
