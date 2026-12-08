# Agent 02 cross-review of ARGUS-004 inventory fixtures

Reviewed `0a4479e` (code) and `9c75d3a` (records) on Agent 01's `feature/agent-01-inventory-fixtures`, based on `38715fb`. The records commit was integrated into `claude/project-thread-1viaw2` (cherry-picked as `ded55b4`). The code commit stays on its isolated branch: DEC-0001 requires the maintainer's ADR 0004 baseline sign-off before work that depends on that baseline is merged.

## Outcome

**Accepted for isolated synthetic development.** It is ready to integrate once DEC-0001 baseline sign-off is recorded. No blocking defects were found.

## Verification in Agent 02's environment

| Check | Result |
| --- | --- |
| ruff, ruff format, mypy | Passed |
| pytest on PostgreSQL 17 + pgvector, runtime role | 137 passed |
| Extra probes (not committed) | 1. A naive timestamp is rejected. 2. A timestamp 6 minutes ahead is rejected, and 4 minutes ahead is accepted. 3. The same record ID from two sources stays on two assets, because source-record identifiers are namespaced by source. 4. The same record with a changed payload in one run creates a second observation on the same asset (see REV-DATABASE-007) |

## Review against MSG-AGENT01-003

| Criterion | Assessment |
| --- | --- |
| Atomic provenance | Correlation, identifiers and the observation are written in the caller's transaction, and the rollback test removes everything. The run must belong to the source, and finding evidence that links to an observation must match its run, asset and time |
| Replay | A replay is keyed by run, source record and canonical payload hash. It returns the original asset and observation, even after the run ends. New records into a finished run are refused |
| Strong-key concurrency | Transaction-scoped advisory locks on hashed strong keys are taken in sorted order before matching, so there is no deadlock between overlapping key sets. A hash collision only adds serialisation. The concurrent-sources test covers two sources racing on one key |
| Identity conflicts | Conflicting strong keys raise `IdentityConflict` with the candidate IDs before any write |
| Run start times | `start_collection_run` uses `clock_timestamp()`. This satisfies the precondition of REV-DATABASE-005. Callers can still insert runs directly with any `started_at`; ADR 0005's helper should become the only creator of runs |
| Five-minute guard (REV-DATABASE-006) | Applied to observations, detections and absences before any write. Resolved on the branch; it closes when the branch is integrated |

## New findings

- **REV-DATABASE-007 (INFO, ARGUS-004/005).** One source record can produce several observations in the same run when its payload changes during collection. That is acceptable as history. Before any later logic reads "the record's state in run R", define which observation wins: the latest `observed_at`, with ties broken by insertion order.
- **REV-DATABASE-008 (INFO, ARGUS-025).** `ingest_observation` locks the `collection_run` row `FOR UPDATE`, so ingestion within one run is serialised. That is correct and simple, and suits page-sized transactions. Revisit throughput with ARGUS-005 load evidence before parallelising pages of one run.
