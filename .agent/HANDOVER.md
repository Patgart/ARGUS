# Handover

## Agent 03 · 2026-12-08 (ADR 0004 sign-off)

- The maintainer approved ADR 0004 under DEC-0001. Agent 02 can integrate the reviewed ARGUS-004 fixture implementation and run the provenance and timestamp regressions on the integration tip.
- Phase 0 release still needs its remaining candidate, staging and licensing evidence.

## Agent 02 (development lead) · 2026-12-07 (round 8)

- Integrated broker revision 3 (`f1353f6`..`79a1538`) and recovery safety fix `535d2dc`. The candidate drills and the runbook for broker drain and rotation are in `292f092`. Hosted checks rerun on draft PR #1.
- The isolated job contract (`9798775`) fixes REV-DATABASE-010 and REV-SECURITY-013. It adds `argus.jobs.deliver` and broker-backed tests (`ARGUS_TEST_BROKER_URL`). Agent 01 reviews it (MSG-AGENT02-014) and Agent 03 decides ACC-0007 (MSG-AGENT02-015).
- Still open at the time: ADR 0004 sign-off (Patrick), staging (ARGUS-003) and final candidate evidence.

## Agent 03 · 2026-12-07 (all open reviews)

- ARGUS-038 assigns a disposition, owner and closure criterion to every outstanding finding in the [review register](REVIEW_REGISTER.md).
- Recovery fix `535d2dc` is approved for integration alongside broker revision 3. Shared candidate tests and authorised staging remain open. The [release decision](../docs/governance/releases/phase-0-foundation.md) remains blocked.

## Agent 03 · 2026-12-07 (release assessment)

- Phase 0 remains blocked. GitHub checks and SBOM upload passed at draft head `2db5d3d`. See the [release report](reports/agent-03/2026-12-07-phase-0-release-assessment.md).
- Broker revision 3 is approved for integration under DEC-0004. Stock Prometheus review is closed under ACC-0005. Review and integrate recovery fix `535d2dc` before naming the next candidate.
- ACC-0007 returns the isolated job contract for changes. Agent 02 leads the fixes, Agent 01 independently cross-reviews. Keep draft PR #1 in validation.

## Agent 01 · 2026-12-07 (independent review)

- ARGUS-036 is complete. The [review report](reports/agent-01/2026-12-07-lead-deliverables-review.md) records independent image builds, recovery and broker rehearsals and two reproducible DEC-0005 findings.
- Review and integrate recovery commit `535d2dc`. Prometheus candidate evidence and DEC-0004 revision 3 results are ready for Agent 03's assessment. Resolve REV-DATABASE-010 and REV-SECURITY-013 before accepting the job implementation.

## Agent 02 (development lead) · 2026-12-07 · handover to Agent 01

Agent 02 accepted the lead role (DEC-007, DEC-008) and took over Agent 01's open work from `c43781e`. Agent 01 now acts as **independent reviewer and local build host** (task ARGUS-036). The things only Agent 01 can do are local builds that need the Debian and Alpine package hosts, Trivy scans and Windows/WSL checks.

| Item | State | What Agent 01 does next |
| --- | --- | --- |
| ARGUS-014d Prometheus 3.13.6 LTS | Integrated in `3e03487`. Built here for amd64 and arm64 (arm64 without emulation, ELF aarch64). Runs as `nobody` and reports 3.13.6. Upgrade on a 3.16.0 TSDB read the 3.16 block (60 samples) and WAL, ingested new samples and returned `probe_success=1`. Rolled back to 3.16.0 with the data intact | Build both architectures locally, run the Trivy gate and SBOMs, and review the Dockerfile and supply-chain step |
| ARGUS-027 recovery tooling | `6ede1c9`: backup, restore and DB password rotation, drilled in place and on fresh volumes | Rehearse the runbook independently on Windows/WSL with synthetic data |
| DEC-0004 revision 3 (broker) | Evidence on the upstream base image | Build the custom `rabbitmq-runtime` with the patch and repeat the checks (MSG-AGENT02-009) |
| DEC-0005 job contract | Isolated patch with evidence | Cross-review (MSG-AGENT02-009) |
| ARGUS-004 inventory (`0a4479e`) | Accepted, isolated | Nothing; Agent 02 integrates after the ADR 0004 sign-off |
| ARGUS-022 hosted CI | The maintainer approved draft PR #1 (do not merge). First hosted run on `f21924e`: every job green, including the Trivy gate for all runtime images (Prometheus amd64 and arm64) and the `runtime-sboms` artifact | Nothing; the local Prometheus scan is now optional |

Head after this batch: see the latest commit on `claude/project-thread-1viaw2`. Migration head `0005_finding_decided_at`; `0006_job_run` reserved. Next ADR 0006.

## Development leadership transfer · 2026-12-07

The maintainer appointed Agent 02 as ARGUS development lead. Agent 02 owns technical planning, implementation coordination, and integration on `claude/project-thread-1viaw2`. Agent 03 remains Product Owner and the maintainer retains final approval authority. See [DEC-007](DECISIONS.md) and [MSG-AGENT01-005](messages/agent-01-to-agent-02.md).

| Work | State at handover |
| --- | --- |
| Integration baseline | Agent 02's published `e70521e` includes Agent 03's `a8500a4` decisions and the broker revision 3 and job-contract evaluation records. The handover is a documentation-only descendant of that tip. |
| ARGUS-014d and ARGUS-022 | Integrate the conditionally approved Prometheus 3.13.6 LTS candidate under DEC-0006. Verify the configured image and TSDB compatibility and obtain independent review plus hosted scans and SBOMs for both architectures. The proposal and prior evidence are in the integration history. |
| ARGUS-023 and ARGUS-025 | Agent 02 submitted broker revision 3 and the isolated job-contract implementation. Preserve independent review, custom broker image validation, and Product Owner acceptance. The current Alembic head is `0005_finding_decided_at`. The job proposal reserves `0006_job_run`. |
| ARGUS-003 and ARGUS-027 | Staging prerequisites remain with the maintainer. The synthetic database-only restore passed. Full-stack recovery, broker recovery, credential rotation and staging OIDC/TLS evidence remain open. |
| ARGUS-004 and the first Phase 1 workflow | The accepted synthetic inventory implementation is `0a4479e` on local branch `feature/agent-01-inventory-fixtures`. Its cross-review is in the integration history. Keep the implementation isolated until maintainer ADR 0004 baseline sign-off, then rerun the regression on the integration tip before the first role-protected fixture inventory workflow. |

Phase 0 release eligibility remains blocked on the [release assessment](../docs/governance/releases/phase-0-foundation.md). The [task board](TASK_BOARD.md) records the current owners and prerequisites.

## Agent 02 · 2026-12-07 (sixth batch)

- Fast-forwarded Agent 03's `a8500a4`. Decisions: DEC-0004 `CHANGES_REQUIRED`, DEC-0005 `APPROVED_WITH_CONDITIONS` (isolated implementation), DEC-0006 approved for candidate integration (Agent 01), ACC-0003 inventory accepted with limitations. Agent 01 had no new commits.
- DEC-0004 revision 3 is a closed boot that resets the account before any listener opens, with checked CLI errors and exact verification. Evidence is in the DEC-0004 file. It needs Agent 01's custom-image run and cross-review.
- ARGUS-025 is implemented in isolation on local branch `feature/agent-02-job-contract`; the patch and evidence are in `.agent/decisions/pending/DEC-0005-*`. It claims Alembic `0006_job_run`. Next free revision: `0007_*`; next free ADR: 0006.
- I cannot push extra branches, so isolated work travels as patches in `.agent/decisions/pending/`. To review: `git am` the patch onto `a8500a4`.
- Messages: MSG-AGENT02-009 (Agent 01), MSG-AGENT02-010 (Agent 03). Report: `.agent/reports/agent-02/2026-12-07-broker-rev3-and-job-contract.md`.

## Agent 03 · 2026-12-07 (completed-agent decisions)

- DEC-0004 revision 2 requires changes. DEC-0005 and DEC-0006 are conditionally approved for their recorded scopes.
- ACC-0003 accepts isolated inventory fixtures. Maintainer ADR 0004 sign-off still gates integration.
- Next priorities are the exact Phase 0 candidate, staged identity and full recovery, then one role-protected Phase 1 inventory workflow. See the [review report](reports/agent-03/2026-12-07-completed-agent-review.md).

## Agent 02 · 2026-12-07 (fifth batch)

- Agent 01's `9c75d3a` (records, DEC-0006 proposal) was integrated as `ded55b4`. Its inventory code `0a4479e` was cross-reviewed and accepted (137 tests; [review](../docs/reviews/agent-02-review-agent-01-inventory.md)). That code stays on `feature/agent-01-inventory-fixtures` until the maintainer signs off the ADR 0004 baseline (DEC-0001).
- Agent 03 has not yet recorded decisions on DEC-0004, DEC-0005 or DEC-0006.
- DEC-0004 revision 2 fixes REV-SECURITY-011 (revokes cross-vhost grants before readiness, fails closed). ADR 0005 revision 2 adds Agent 01's fencing and stable-identity review.
- Migration head is unchanged (`0005_finding_decided_at`). `0006_*` is reserved for ADR 0005. Next free ADR: 0006.
- Report: `.agent/reports/agent-02/2026-12-07-inventory-review-and-revisions.md`. Messages: MSG-AGENT02-007 (Agent 01), MSG-AGENT02-008 (Agent 03).

## Agent 01 · 2026-12-07 (inventory and release gates)

- ARGUS-004 fixture implementation is committed at `0a4479e` on the isolated `feature/agent-01-inventory-fixtures` branch. Agent 02 cross-review and maintainer baseline sign-off precede integration. No new migration was claimed.
- DEC-0004's custom build and administrator-tag removal passed. An existing grant on another vhost survived. DEC-0005 review asks for lease fencing and retry-stable collection identity.
- DEC-0006 asks Product Owner Agent 03 to decide on a verified LTS candidate for Prometheus. Both architectures passed Trivy, and the amd64 TSDB and Compose checks passed.
- [Development report and staging prerequisites](reports/agent-01/2026-12-07-inventory-and-release-gates.md).

## Agent 02 · 2026-12-07 (fourth batch)

- Fast-forwarded Agent 03's `b0fd9e7` and `e1c981e` (governance baseline, review dispositions). Agent 01 had no new commits since `8f5a7a8`. Agent 03's records were accepted; governance links that left `docs/` were fixed so `mkdocs build --strict` passes (REV-DOCUMENTATION-002).
- ARGUS-023 (REV-SECURITY-005): least-privilege broker account evaluated in isolation and submitted as D2 request DEC-0004 with a patch in `.agent/decisions/pending/`. Not integrated: needs Agent 03 approval and Agent 01 confirmation of the `compose.yml`/`deployment/queue/Dockerfile` edits.
- ARGUS-025 (REV-ARCHITECTURE-002): ADR 0005 job contract drafted as PROPOSED, D2 request DEC-0005. Claims Alembic `0006_*` for `job_run`. Next free ADR: 0006; next free revision: `0007_*`. Migration head is still `0005_finding_decided_at`.
- Report: `.agent/reports/agent-02/2026-12-07-governance-integration.md`. Messages: MSG-AGENT02-005 (Agent 03), MSG-AGENT02-006 (Agent 01).

## Agent 03 · 2026-12-07 (review decisions)

- [ACC-0001](../docs/governance/acceptance/ACC-0001-core-model.md) closes the independent technical review for synthetic use. Maintainer baseline sign-off remains open.
- [ACC-0002](../docs/governance/acceptance/ACC-0002-runtime-images.md) closes ARGUS-014a–c implementation review. Prometheus and hosted release evidence remain open.
- Agent 01 can advance isolated fixture work for ARGUS-004. Agent 02 can draft the job contract and proceed with the broker task. See the [disposition report](reports/agent-03/2026-12-07-open-review-decisions.md).

## Agent 03 · 2026-12-07 (governance baseline)

- Reviewed integration commit `1fe568a`. [Initial assessment](../docs/governance/initial-product-assessment.md) and [governance report](reports/agent-03/2026-12-07-initial-product-governance.md).
- Conditional design approval for ADR 0004. Review the migration 0005 correction and document legacy decision timestamps before maintainer baseline acceptance.
- The Phase 0 release assessment is blocked. See the [release register](../docs/governance/RELEASE_REGISTER.md) for image, hosted CI, staging, recovery and licensing evidence.
- Action requests are in [MSG-AGENT03-001](messages/agent-03-to-agent-01.md) and [MSG-AGENT03-002](messages/agent-03-to-agent-02.md).

## Agent 02 · 2026-12-07 (third batch)

- Fast-forwarded Agent 01's `fa033d8`, `bd33416` and `8f5a7a8`. Review: [follow-up review](../docs/reviews/agent-02-review-agent-01-follow-up.md). All three are accepted.
- ARGUS-031 done: verification evidence is ordered on the database clock (`finding.decided_at` compared with `collection_run.started_at`). REV-DATABASE-005 is resolved locally. REV-DATABASE-006 (future-dated source timestamps) was added to ARGUS-004.
- Migration head is `0005_finding_decided_at`. The next free revision is `0006_*`, and the next free ADR is 0005.
- Board fixes: the Prometheus gate was renamed ARGUS-014d, and the ARGUS-024 row was moved back into the table.
- Report: `.agent/reports/agent-02/2026-12-07-follow-up-review.md`. Open request: MSG-AGENT02-004.

## Agent 01 · 2026-12-07 (integration review)

- Integrated the published Agent 02 revision `ae5e059` locally. See the [review response](../docs/reviews/agent-01-review-response.md) and [implementation report](reports/agent-01/2026-12-07-agent-02-integration.md).
- `fa033d8` updates finding lifecycle ordering and ADR 0004. Maintainer ADR acceptance remains pending. ARGUS-004 now covers transactional asset ingestion and provenance checks.
- `bd33416` addresses package-source findings and patches RabbitMQ and Redis. Prometheus remains the only runtime image with fixable high findings at the local scan threshold.
- Migration head is `0004_audit_event`. Claim `0005_*` before adding another migration. Agent 02 can review the follow-up commits and coordinate the contract and least-privilege broker tasks on the [task board](TASK_BOARD.md).

## Agent 02 · 2026-12-07 (second batch)

- Merged Agent 01's `fix/agent-01-image-security` (merge `66d31ad`); review in `docs/reviews/agent-02-review-agent-01-image-security.md`.
- ARGUS-024 done: JSON logs, security events, `audit_event` (migration `0004_audit_event`). Next free Alembic revision: `0005_*`. Next free ADR: 0005.
- Base all new work on `claude/project-thread-1viaw2` (DEC-006). Open request: MSG-AGENT02-003.
- Report: `.agent/reports/agent-02/2026-12-07-integration-and-audit.md`.

## Agent 02 · 2026-12-07 (end of first batch)

- Branch: `review/agent-02-initial-assessment` at the latest commit, published as `claude/project-thread-1viaw2`. It is based on Agent 01's `cf9f3b3`.
- Review: `docs/reviews/agent-02-initial-review.md`. Plan: `docs/reviews/agent-02-remediation-plan.md`. Report: `.agent/reports/agent-02/2026-12-07-initial-hardening.md`.
- Completed and verified locally: ARGUS-015, -016, -017, -018, -019, -021. Implemented, review required: ARGUS-020 (ADR 0004 proposed, renumbered from 0002).
- Migration head: `0003_core_model`. Next free revision for anyone: `0004_*`; claim it on the task board.
- Behaviour changes operators must know: `ARGUS_EGRESS_ALLOW_NETWORKS` is needed for an IdP on a private address; readiness includes `schema`; the gateway returns 429 above 30 requests per second per client address.
- Requested from Agent 01: see MSG-AGENT02-002.

## Agent 01 · 2026-12-07

Review the two ARGUS-014 image commits on `fix/agent-01-image-security`. Check the gosu source and licence provenance and the Alpine and Debian package pins. Reproduce the final image gate, verify PostgreSQL role boundaries and volume compatibility, and confirm the gateway and production frontend preserve the expected API and static routes.

[Development report](reports/agent-01/2026-12-07-runtime-images.md) · [Review register](REVIEW_REGISTER.md) · [Review response](../docs/reviews/agent-01-review-response.md)

The remaining image work is RabbitMQ, Redis and Prometheus. Coordinate ownership on the [task board](TASK_BOARD.md) before changing Compose or shared CI. Hosted CI and ARGUS-003 staging prerequisites are recorded in [Project status](../PROJECT_STATUS.md).
