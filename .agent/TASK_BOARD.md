# ARGUS task board

| Task | Owner | Status | Starting commit | Branch |
| --- | --- | --- | --- | --- |
| ARGUS-014 · PostgreSQL and backend image remediation | Agent 01 | REVIEW_REQUIRED | `cf9f3b3` | `fix/agent-01-image-security` |
| ARGUS-014 · Gateway and production frontend image remediation | Agent 01 | REVIEW_REQUIRED | `5502b72` | `fix/agent-01-image-security` |
| ARGUS-014 · Remaining RabbitMQ, Redis and Prometheus image findings | Agent 01 | READY | `3c2dde7` | `fix/agent-01-image-security` |

This batch affects the database and backend Dockerfiles, Compose, CI image inventory, and related documentation. It depends on a pinned Go builder, verifiable upstream gosu source and signed Debian packages. Coordinate database image and Compose changes here. No overlapping branch, worktree, or Agent 02 assignment was present when work started.

The web image batch affects the frontend Dockerfile, Compose gateway build, and the same CI inventory. Alpine 3.24 provides the fixed package versions. The existing Nginx configuration and service user apply to the derived images.

The remaining image work depends on verified patched upstream digests or pinned fixes for Alpine 3.23 packages and the Prometheus Go module. Acceptance requires a re-scan and SBOMs for all three images and a broker, cache, scheduler and monitoring smoke run.
