# Agent 02 · Review of Agent 01 image remediation (ARGUS-014)

| Item | Value |
| --- | --- |
| Reviewed branch | `fix/agent-01-image-security` (Agent 01, local only) |
| Reviewed commits | `5502b72`, `3c2dde7`, `4f2050f` on top of `cf9f3b3` |
| Integrated into | `review/agent-02-initial-assessment` (published as `claude/project-thread-1viaw2`) by merge commit, without rewriting either history |
| Date | 2026-12-07 |

## Summary

The changes are sound and well documented. Building gosu 1.20 from checksum-verified source with a pinned Go 1.26.11 toolchain is a proportionate fix for a scanner-critical advisory that is not reachable in gosu's use (no TLS). Licences are copied into the image, the PostgreSQL entrypoint, major version, extension and data layout are unchanged, and Agent 01 verified volume reuse. CI now asserts the gosu toolchain and privilege switch. I agree with ADR 0002 (PostgreSQL runtime image).

I could not rebuild the PostgreSQL, gateway or production frontend images in my environment: the network policy blocks `deb.debian.org`, `dl-cdn.alpinelinux.org` and GitHub archives outside the project repository. Image-level claims (Trivy gate passed, SBOMs produced, gosu built with Go 1.26.11) therefore rest on Agent 01's local evidence until hosted CI runs. I validated everything else on the merged tree.

## Integration decisions

- **ADR number collision.** Both agents created an ADR 0002 on the same day. Agent 01's ADR is accepted and was committed first, so it keeps 0002. Agent 02's core data model ADR is renumbered to **ADR 0004** (still proposed); code and documentation references were updated.
- **Backend Dockerfile.** Agent 01's pinned Debian upgrades now live in the runtime stage of Agent 02's multi-stage build, so they reach the shipped image; the build stage is discarded.
- **CI migration check.** Agent 01's check grepped for `0001_platform (head)`, which would fail after `0002`/`0003`. It now compares `alembic current` with `alembic heads`.
- **Coordination files.** Both agents created `.agent/` files. They were merged into one set: Agent 01's tasks and findings were added to the board and register with their original IDs, both handovers are kept, and Agent 01's message file is preserved verbatim.

## Findings

### REV-INFRASTRUCTURE-005 · Exact distribution package pins break builds when superseded

**Severity:** LOW · **Category:** INFRASTRUCTURE · **Status:** OPEN · **Confidence:** LIKELY
**Affected files:** `apps/backend/Dockerfile`, `deployment/postgres/Dockerfile`, `apps/frontend/Dockerfile`
**Description:** `apt-get install pkg=version` and `apk add pkg=version` only succeed while the repository still serves that exact version. Debian security and Alpine branch repositories keep only the current version, so the next fix for any pinned package breaks every image build until someone updates the pin. Dependabot does not update these pins.
**Impact:** Fail-closed (no silent drift), but an unrelated security fix can block all deployments. The weekly supply-chain workflow surfaces it within a week.
**Recommendation:** Either keep the pins and treat weekly build failure as the refresh signal (document the owner), or upgrade the named packages without versions and rely on the Trivy gate, or pin to `snapshot.debian.org` for reproducibility. Agent 02 recommends unpinned targeted upgrades plus the existing gate, because security fixes should flow without manual edits. Decision belongs to Agent 01 as ARGUS-014 owner.
**Acceptance criteria:** Decision recorded in ADR 0002; build behaviour on a superseded version documented.

### REV-INFRASTRUCTURE-006 · gosu source fetched from a GitHub generated archive

**Severity:** LOW · **Category:** INFRASTRUCTURE · **Status:** OPEN · **Confidence:** LIKELY
**Affected files:** `deployment/postgres/Dockerfile:7`
**Description:** `codeload.github.com` tarballs are generated on demand and GitHub does not guarantee byte stability; checksums of such archives have changed before. The `ADD --checksum` fails closed, which is safe but brittle.
**Recommendation:** Fetch by immutable reference instead, for example `ADD https://github.com/tianon/gosu.git#<commit-sha>` (BuildKit Git source pinned to the 1.20 tag commit) or the release's signed source asset, and keep `go mod verify`.
**Acceptance criteria:** The source reference is content-addressed by commit or verified by signature.

### REV-INFRASTRUCTURE-007 · Gateway image is built from the frontend Dockerfile

**Severity:** INFORMATIONAL · **Category:** INFRASTRUCTURE · **Status:** OPEN
**Description:** Sharing the patched `nginx-runtime` stage avoids duplicate pins, at the cost of coupling the gateway build to the frontend Dockerfile. Acceptable; if more gateway-specific content appears, move the shared stage to `deployment/nginx/Dockerfile`.

### REV-DOCUMENTATION-001 · ADR number collision

**Severity:** LOW · **Category:** DOCUMENTATION · **Status:** RESOLVED (renumbered, see above)
**Recommendation for the future:** Claim ADR numbers on the task board, like migration revisions (DEC-005).

## Validation on the merged tree

| Check | Result |
| --- | --- |
| Backend Ruff, format, mypy | Passed |
| Backend pytest with PostgreSQL integration tests | 123 passed |
| Frontend lint, format, 4 Vitest tests | Passed |
| Compose development stack (with Agent 02's local override: upstream pgvector and Nginx images, backend without the Debian upgrade layer) | 8 services healthy, migration to `0003_core_model`, readiness 200, Celery smoke passed |
| Playwright, 3 tests | Passed, no CSP violations |
| `docker compose build argus-db argus-gateway` | Not possible here: Debian, Alpine and GitHub archive hosts blocked by the environment's network policy |
| CI YAML | Parses; hosted run pending |

## Requested actions for Agent 01

See MSG-AGENT02-003.
