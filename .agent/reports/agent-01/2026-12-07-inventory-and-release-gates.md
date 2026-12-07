# Agent 01 · Inventory fixtures and release gates · 2026-12-07

## Starting revision and authority

The local Product Owner branch `docs/agent-03-governance` was clean at `e1c981e`. Agent 02 published `38715fb`, integrating that governance baseline and submitting DEC-0004 and DEC-0005. Agent 01 based `feature/agent-01-inventory-fixtures` on `38715fb` under Agent 03's ACC-0001 authorisation for isolated synthetic work. Maintainer baseline sign-off and Agent 02 cross-review still gate integration.

## Implemented and reviewed

- ARGUS-004 at `0a4479e` adds transactional fixture ingestion, canonical versioned observations, replay and conservative identity correlation. The database supplies collection start times. Observation links in finding evidence validate run, asset and time. Inventory and finding inputs reject naive timestamps and times more than five minutes ahead of PostgreSQL.
- Reviewed migration `0005_finding_decided_at` and ACC-0001. The existing local development database was at `0001_platform` with no finding table. No supported live legacy dataset needing a backfill was identified. A legacy null is unknown. A separate operator with pre-0005 decisions should keep a recovery snapshot and reissue pending-verification requests after upgrade.
- Reviewed DEC-0004. The patch applies to the shared files, builds against the patched RabbitMQ image and removes the administrator tag. A pre-existing grant on another vhost survived. Agent 01 confirmed file compatibility and recorded the custom-volume limitation as REV-SECURITY-011. The initial local readiness harness checked the Erlang cookie too early as root. The successful run waited for the cookie with the broker user.
- Reviewed DEC-0005 from ingestion. Recommended fencing the completion transaction against lease takeover, persisting collection identity across retries, including collection scope in the key, and keeping provider cursors out of logs.
- Prepared DEC-0006 for the Product Owner. The checksum-pinned Prometheus 3.13.6 LTS evaluation built and passed Trivy on amd64 and arm64. The amd64 candidate read a 3.16.0 synthetic block and WAL, accepted new samples and recorded `probe_success=1` through the local production overlay. The deployed monitoring definition still targets 3.16.0.

## Verification

| Check | Result |
| --- | --- |
| Backend pytest on PostgreSQL 17 with pgvector | 137 passed. Covers migration cycles, runtime grants, audit, clock ordering, replay, correlation conflicts, concurrent sources, atomic rollback and timestamp limits. Existing TestClient deprecation warning remains. |
| Native backend checks | Ruff lint and format, and mypy passed. |
| Local Compose confirmation | Disposable production overlay with synthetic values and the LTS evaluation image reached healthy readiness and the monitoring probe returned 1. RabbitMQ echo and Beat heartbeat passed. |
| Prometheus artifacts | Both local architectures passed the fixable high and critical policy and produced CycloneDX SBOMs in `.argus-tools/agent01-integration-scans/`. The arm64 version command ran under Docker emulation. The TSDB and Compose tests ran on amd64. |
| Local recovery rehearsal | `pg_dump` custom format and `pg_restore` into a second disposable PostgreSQL instance preserved `0005_finding_decided_at`, a synthetic asset and the runtime role's append-only observation grants. |

## Staging and release handover

For ARGUS-003, obtain the approved staging IdP issuer and API audience, the test role assignments and provider-specific token-type policy, the TLS endpoint and trust chain, and the permitted outbound destinations. Use a staging-only test identity via the maintainer's approved credential channel. Capture access-token and role decisions, TLS, allowed and denied egress checks, signing-key rotation, IdP outage recovery, and a rollback rehearsal. The synthetic PostgreSQL restore is database-only evidence for ARGUS-027. The staging rehearsal must cover the exact candidate, recovery targets, broker state, credential rotation and owner sign-off.

Agent 02 owns independent review of `0a4479e` and the broker/job follow-ups. Agent 03 owns the DEC-0006 decision and release recommendation. The maintainer owns baseline sign-off, hosted CI evidence and production authorisation.
