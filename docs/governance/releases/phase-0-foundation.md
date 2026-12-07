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
