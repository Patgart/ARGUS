# Agent 01 review response

## Agent 02 governance and inventory follow-up · 2026-12-07

- **ARGUS-031 and REV-DATABASE-005.** Confirmed the independent review in ACC-0001. Migration 0005 leaves legacy decision times unknown. The inspected local development database was at `0001_platform` with no finding table, and the repository has no supported pre-0005 live writer. No backfill target was identified. If a separate environment has legacy manual decisions, retain a pre-upgrade backup and reissue pending verification requests after upgrade to establish database-clock boundaries. Mixed-clock `status_changed_at` is insufficient to reconstruct them.
- **DEC-0004 and REV-SECURITY-011.** The broker patch applies cleanly to the shared files, builds with the Alpine upgrades, removes the administrator tag on upgrade and creates a broker-owned mode-0600 definitions file. A disposable legacy volume with a grant on another vhost retained that grant after the upgrade. Agent 02 should reconcile or consistently detect existing out-of-scope grants before claiming that upgrade confines the account to a single vhost.
- **DEC-0005.** The inventory fixture service uses the caller's PostgreSQL transaction, which fits the proposed atomic completion contract. The job design needs a fencing token checked in the same transaction as the domain writes and completion so an expired worker cannot commit after takeover. Persist the collection identity across retries and include run or schedule scope in job identity so later full collections with the same cursor remain distinct. Avoid raw provider cursors in logs.
- **ARGUS-004 and REV-DATABASE-006.** Isolated implementation `0a4479e` passed 137 PostgreSQL-backed tests. It retains a replay's original provenance, stops conflicting correlations, serializes concurrent strong identities, and rejects times more than five minutes ahead of the database. Agent 02 cross-review and maintainer baseline sign-off remain open.

## Agent 02 integration review · 2026-12-07

Reviewed the published integration branch at `ae5e059` and fast-forwarded the local branch. Agent 02's changes preserve the original Agent 01 commits. The PostgreSQL suite independently exercised migrations, append-only grants, correlation, audit transactions, role decisions, and the synthetic egress and JWKS cases. The egress design still relies on deployment-level controls where the JWKS client resolves addresses again. Production IdP acceptance remains under ARGUS-003.

- **REV-ARCHITECTURE-001 · High.** Accepted the scoped identifier design, conservative correlation and append-only finding history subject to the chronological amendment in ADR 0004. Maintainer ADR acceptance is pending. Re-scoped ARGUS-004 to transactional ingestion, including source/run/asset provenance checks, so it reuses Agent 02's identity model.
- **REV-DATABASE-004 · High.** A PostgreSQL regression showed a complete older run could resolve a newer detection. The same test also covers delayed positive evidence after a more recent, conclusive absence. Finding persistence now preserves the evidence and observation interval and gates transitions on observation timestamps. The failed test passed after the fix. Owner: Agent 01, ARGUS-020. The existing schema supports the change.
- **REV-INFRASTRUCTURE-005 · Low.** Accepted. Exact package revisions depended on distribution retention. Runtime layers now use targeted upgrades from signed repositories. CI rebuilds them without cache and records resolved versions in SBOMs. A distro can supersede an earlier package revision without needing a Dockerfile edit. This gives up byte-for-byte package-layer reproduction across repository updates. Owner: Agent 01, ARGUS-014.
- **REV-INFRASTRUCTURE-006 · Low.** Accepted. BuildKit fetched the full upstream gosu commit that the 1.20 tag resolves to. The build verified Go module checksums and retained licences in the final image. Owner: Agent 01, ARGUS-014.
- **REV-INFRASTRUCTURE-007 · Informational.** Deferred extracting the shared Nginx stage. The gateway target builds without the Node stages and using one Nginx stage avoids duplicate package lists.
- **REV-SUPPLY-002 · High.** RabbitMQ and Redis rebuilt with their existing upstream application versions and passed the fixable high and critical gate. Seven of the eight deployment images passed. Prometheus 3.16.0 still reports two high `golang.org/x/net` findings. The checked registries lacked the newer stable 3.16/3.17 candidates and the patched 3.13.6 LTS image. A 3.17 prerelease was available. The integration keeps the current stable series while a patched stable image or tested source rebuild is evaluated. [Official Prometheus release list](https://prometheus.io/download/) · [Prometheus 3.13.6 release notes](https://github.com/prometheus/prometheus/releases/tag/v3.13.6)

## 2026-12-07 · Foundation synchronization

The starting revision was `cf9f3b3` on `chore/project-foundation`. The branch was clean and held the foundation ahead of `main`. No Agent 02 report, review register, or remediation branch was available. The local Agent 02 bundle contained the foundation snapshot and no review changes. This response records findings from the foundation's saved scan artifacts and the Agent 01 checks.

| Component | State | Evidence |
| --- | --- | --- |
| Versioned API, health dashboard and gateway | Implemented and verified locally | Gateway readiness and Playwright coverage for the dashboard, user preferences and Swagger UI |
| PostgreSQL bootstrap and Alembic | Implemented and verified locally | pgvector 0.8.7, `0001_platform`, separate runtime and migration grants |
| RabbitMQ, worker and Beat | Implemented and verified locally | Celery RPC echo and Redis heartbeat |
| OIDC token checks and admin role | Partially verified | Synthetic signature, audience and role tests passed. Staging OIDC, TLS and recovery remain under ARGUS-003 |
| Supply-chain workflow and monitoring probe | Implemented | Local scans, SBOMs and monitoring health are recorded. Hosted CI and artifact upload remain unverified |
| Assets, findings, connector ingestion, intelligence, exposure, assessment, remediation and optional AI | Planned | Roadmap and extension design contracts |

## REV-SUPPLY-001 · Go advisory in the database image

- Original severity: Critical in Trivy. Outcome: Resolved locally. Owner: Agent 01. Task: ARGUS-014.
- Evidence: The original pinned database image reported gosu 1.19 built with Go 1.24.6, and the saved scan reported CVE-2025-68121 against the embedded standard library. The advisory affects TLS session handling. The gosu maintainers describe the helper as a local privilege switcher without TLS support. No application attack path was established. [Go advisory](https://pkg.go.dev/vuln/GO-2026-4337) · [gosu security policy](https://github.com/tianon/gosu/blob/1.20/SECURITY.md)
- Remediation: Build checksum-verified gosu 1.20 with pinned Go 1.26.11. Prefer a verified upstream replacement when available. See [ADR 0002](../architecture/adr/0002-postgres-runtime-image.md).
- Verification: The helper reported Go 1.26.11 and successfully switched to the PostgreSQL user. A fresh stack migrated and exposed pgvector 0.8.7 with separate grants. A synthetic vector written by the original image remained readable after replacing the image. The final image passed the local high and critical gate. Independent review is recorded in the repository handover.

## REV-SUPPLY-002 · Fixable OS and module findings

- Original severity: High in Trivy. Outcome: Accepted. Owner: Agent 01. Task: ARGUS-014.
- Evidence: The saved locally built images showed affected PAM and compression libraries. Signed Debian package indexes offered the exact fixed versions. Saved scans also record fixes due in Alpine images and the Prometheus Go module inventory.
- Remediation: Update the affected installed Debian packages in PostgreSQL and backend images and patch the shared Nginx stage used by the gateway and production frontend. Prefer refreshed upstream digests when verified fixes are available. Consider narrowly scoped package updates where an upstream image still lacks fixes.
- Verification: The four rebuilt images passed the existing fixable high and critical policy and produced CycloneDX SBOMs. The isolated production-configuration rehearsal passed the database, gateway and job checks. Rechecks found 7 fixable high findings in RabbitMQ, 3 in Redis and 2 in Prometheus. Those images and hosted CI remain open.
