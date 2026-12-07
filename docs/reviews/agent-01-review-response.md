# Agent 01 review response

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
