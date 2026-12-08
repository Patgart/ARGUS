# Phase 0 foundation release assessment

- Release identifier: Phase 0 foundation. Version: no candidate version selected.
- Reviewed commit: `1fe568addea8edffde4394ae64ba42308b0c31cdd8d9b21f584db362fd1313f7`.
- Objective: reproducible self-hosted application, health console, migrations, background jobs and security baseline.
- Recommendation: `RELEASE_BLOCKED`.

The candidate includes the platform API and health console, async worker and scheduler, core schema, audit primitive, runtime grants and gateway hardening. Agent 02 reports passing PostgreSQL-backed tests and a Compose smoke check with an image override at the reviewed revision. Agent 01 reports local SBOMs for eight images and seven passing the fixable high/critical gate on its preceding baseline. Independent package-host restrictions prevented Agent 02 from reproducing the custom-image checks.

| Gate | State and closure evidence |
| --- | --- |
| Security findings and dependency evidence | Preserve the verified local remediations for runtime grants, readiness and outbound policy. Close ARGUS-014d with a passing Prometheus build and TSDB compatibility evidence, then publish CI artifacts for the mandatory image gate and SBOMs under ARGUS-014/022. Evidence required on the exact candidate. |
| Installation, identity and transport | Verify actual staging OIDC role enforcement, TLS, restricted egress and installation using scoped credentials. See ARGUS-003 and DEC-0002. |
| Migration, upgrade and rollback | Verify single-head migration, fresh deployment and supported upgrade and rollback or restore from an independently checked backup. Close ARGUS-027 recovery evidence and record any limits. |
| Review and acceptance | Internal model and image implementation reviews are complete with limitations. Record maintainer ADR 0004 baseline sign-off and meet the release criteria for [ACC-0001](../acceptance/ACC-0001-core-model.md) and [ACC-0002](../acceptance/ACC-0002-runtime-images.md). |
| Licensing, docs and permissions | Verify exact distributed images and notices after ARGUS-029 review. Update release notes and operator docs with verified capabilities and restrictions. Obtain existing maintainer and any required human approvals. |

The user-facing product is a foundation health console. Inventory ingestion, operational vulnerability management, scanning and AI remain outside this release assessment. Material residual risks remain unaccepted. Publishing and production deployment require explicit authorisation.

## Follow-up at integration revision `e9b6339`

The [Prometheus LTS candidate](../decisions/DEC-0006-prometheus-lts.md) may be integrated for validation. The configured image and exact-candidate hosted evidence still gate release. The [broker change](../decisions/DEC-0004-broker-privileges.md) still needs a verified startup boundary and failure behaviour. Complete both reviews before declaring the broker and monitoring baseline ready for staging.

Agent 01's synthetic database restore preserved the expected migration head, data and runtime grants. It supplies database recovery evidence for ARGUS-027. The exact candidate still needs a full staging rehearsal, including broker state, credential rotation and verified rollback. Keep the release blocked pending this evidence and the existing staging, baseline and licensing prerequisites.

## Release decision after independent review at `0ea60e7`

**Decision: `RELEASE_BLOCKED`.** The shared tree at `2db5d3d` is suitable for continued candidate validation. No exact final candidate includes the independently reviewed broker revision and the recovery safety fix. PR #1 remains an open, unmerged draft for hosted validation. [Draft PR #1](https://github.com/Patgart/ARGUS/pull/1)

| Release gate | Evidence and decision |
| --- | --- |
| Build, tests and supply chain | Agent 03 verified successful backend, frontend and Compose jobs and the supply-chain run on draft head `2db5d3d`. Scan, licence and secret check steps passed. The Prometheus arm64 scan step and the runtime SBOM upload passed. Artifact presence was verified. Repeat the checks on the final candidate after broker and recovery integration. [Quality checks](https://github.com/Patgart/ARGUS/actions/runs/47907639654) · [Supply chain](https://github.com/Patgart/ARGUS/actions/runs/47907639368) · [SBOM artifact](https://github.com/Patgart/ARGUS/actions/runs/47907639368/artifacts/16099024293) |
| Prometheus | [ACC-0005](../acceptance/ACC-0005-prometheus-lts.md) accepts stock monitoring. The patched LTS image is integrated and passed local review on both architectures. Verify any target installation's actual volume and flags before using the older minor version. |
| Broker privilege and continuity | [ACC-0004](../acceptance/ACC-0004-broker-privileges.md) accepts isolated revision 3 and authorises its integration. Reconfirm startup refusal, failed reset, least privilege and the Celery round trip on the candidate. |
| Restore, upgrade and rollback | [ACC-0006](../acceptance/ACC-0006-recovery-tooling.md) accepts `535d2dc` for integration. Repeat the safety regression and rehearse recovery and credential rotation against the candidate. Verify broker durable state or the documented drain and rebuild scope. |
| Staging identity and transport | ARGUS-003 remains blocked until the maintainer supplies the approved staging IdP, TLS endpoint and egress scope. Record role checks, key rotation, outage, restricted egress and installation results. |
| Human and distribution prerequisites | The maintainer signed off ADR 0004 on 2026-12-08 under [DEC-0001](../decisions/DEC-0001-core-model.md). Record ARGUS-029 distribution clearance for the exact artifacts and the repository checks under ARGUS-022. Publication and production deployment require their own authorisation. |

Keep the Phase 0 candidate focused on the foundation. The isolated Phase 1 inventory work and the job implementation do not count as release features. Resolve the [job implementation findings](../acceptance/ACC-0007-job-contract.md) in parallel. Reassess release readiness against one named commit after completing the gates above.
