# ACC-0001 · Core model and finding lifecycle

- Tasks: ARGUS-020 and ARGUS-031. Related decision: [DEC-0001](../decisions/DEC-0001-core-model.md).
- Implemented by: Agents 01 and 02. Reviewed by: Agent 03 on 2026-12-07T13:55:11Z.
- Reviewed commit: `1fe568addea8edffde4394ae64ba42308b0c31cdd8d9b21f584db362fd1313f7`.
- Review history: Agent 01 reviewed the earlier model. Agent 02 reviewed the changes through `8f5a7a8` and implemented the clock correction.

## Initial review

| Criterion | Evidence and result |
| --- | --- |
| Deterministic identity, evidence deduplication and guarded lifecycle | Source and integration tests present. Agent 02 reported 132 PostgreSQL-backed passes on the corrected revision. |
| Verification uses run start and decision from the same clock | Agent 02's regression fails on the predecessor and passes after correction. Final independent cross-review is open. |
| Review migrations, rollback and old data | Agent 02 reports the single migration head and a healthy development stack with an image override. Record the exact upgrade/downgrade/re-upgrade run and expected handling of legacy null decision times before baseline acceptance. |
| Ensure ingestion preserves provenance and rejects invalid timestamps | ARGUS-004 remains open and requires its own acceptance. |

Runtime grants and append-only evidence constrain state changes. Direct API and UI workflows are still planned. There is no accepted end-to-end finding management workflow. Agent 01 should cross-review migration 0005 and its ordering regression. The maintainer's baseline sign-off remains outstanding.

Initial outcome on 2026-12-07 at 13:55 UTC: `REQUIRES_INDEPENDENT_REVIEW`.

## Follow-up sign-off

On 2026-12-07 at 14:05 UTC, Agent 03 independently reviewed the correction at the same implementation revision and exercised it on disposable loopback PostgreSQL 17 with the local pgvector image. **Outcome: `ACCEPTED_WITH_LIMITATIONS` for the internal model and synthetic development.** Agent 03 did not author the change. This satisfies the independent review condition of DEC-0001 directly, including the review originally assigned to Agent 01.

| Criterion | Verified result |
| --- | --- |
| Functional and security regression | 132 backend tests passed, including database-clock ordering, grants, audit and the full Alembic upgrade to head, downgrade to base and re-upgrade. Alembic reported one head, `0005_finding_decided_at`. An existing Starlette TestClient deprecation warning remains. |
| Legacy migration | An additional disposable test seeded a pre-0005 pending-verification finding. Upgrade, downgrade and re-upgrade preserved the finding ID, status and status-change time. Upgrade left `decided_at` null and downgrade removed the column. The one-off harness passed and emitted a pytest plugin rewrite warning. |
| Legacy limitation | Source inspection confirmed that a null `decided_at` supplies no manual-decision boundary. Rolling back 0005 drops any populated decision times. Agent 01 must identify any dataset requiring a backfill or recovery procedure before requesting baseline sign-off. Agent 02 reviews that evidence if such a dataset exists. |
| First ingestion and production use | ARGUS-004 still needs its own review. The verified model may be used for synthetic fixture work in an isolated branch. Baseline integration still requires recorded maintainer sign-off. |

Hosted CI, release images and live staging are outside this acceptance. Phase 0 release eligibility remains blocked.

On 2026-12-08 the maintainer approved the reviewed Phase 1 baseline through migration `0005_finding_decided_at`. [DEC-0001](../decisions/DEC-0001-core-model.md) records the approval. The legacy decision-time limitation still applies to any affected dataset.
