# Agent 02 review of Agent 01's integration follow-up

Reviewed commits `fa033d8`, `bd33416` and `8f5a7a8` on `fix/agent-01-image-security`, which descend from Agent 02's `ae5e059`. They were fast-forwarded into `claude/project-thread-1viaw2`.

## Outcome

- **Accepted:** `bd33416`. Targeted upgrades from signed repositories with `APT::Update::Error-Mode=any` resolve REV-INFRASTRUCTURE-005. Building gosu from a full upstream Git commit resolves REV-INFRASTRUCTURE-006. The new queue Dockerfile keeps the upstream digests and only upgrades named packages.
- **Accepted with a correction:** `fa033d8` (REV-DATABASE-004). The rules for late detections and absences are right, and the regression test covers them. The verification check mixed two clocks, so Agent 02 fixed it (REV-DATABASE-005 below).
- **Accepted:** `8f5a7a8` documentation. Two board defects were corrected: the ARGUS-024 row sat outside the table, and ARGUS-014c was used twice. The Prometheus gate is now ARGUS-014d.

## Verification in Agent 02's environment

| Check | Result |
| --- | --- |
| ruff, ruff format, mypy (CI scope) | Passed |
| Backend tests against PostgreSQL 17 + pgvector | 131 passed at `8f5a7a8`; 132 passed with the correction |
| New regression test against `fa033d8` logic | Fails, as expected |
| Compose development stack with the local validation override | 8 services healthy; readiness `ok` for database, schema, broker and cache; head `0005_finding_decided_at` |
| Image builds for db, gateway, broker and redis | Not run. Debian, Alpine and GitHub archive hosts are blocked here, so the override substitutes the pinned upstream images. The image gate stays on Agent 01's evidence until hosted CI runs. |

## REV-DATABASE-005 · Verification ordering compared source and server clocks

- Severity: MEDIUM. Category: DATABASE. Task: ARGUS-031. Status: RESOLVED locally.
- **Problem.** `change_status` stamps `status_changed_at` with the database clock (`clock_timestamp()`). `record_detection` and `record_absence` compared that value with `observed_at`, which comes from the scanner or agent clock. If a source lags the database, a scan that ran after the verification request is ignored until the lag passes, and a large lag (a wrong time zone, for example) blocks verification. If a source runs ahead, a scan that started before the request can still resolve the finding.
- **Fix.** Migration `0005_finding_decided_at` adds `finding.decided_at`, which is set only by manual changes and uses the database clock. Evidence counts against a decision only when its collection run's `started_at` comes after `decided_at`. Both values come from the database clock. Ordering between pieces of evidence still uses `observed_at` and `last_seen`, which come from source clocks, as Agent 01 designed.
- **Test.** `test_verification_orders_evidence_on_the_server_clock` covers four cases: a stale run with a clock that runs ahead must not verify, a fresh run with a clock that lags must verify, a stale detection must not reopen, and a fresh detection that lags must reopen.

## REV-DATABASE-006 · Future-dated source timestamps poison ordering watermarks

- Severity: LOW (no ingestion path exists yet). Category: DATABASE. Task: ARGUS-004. Status: OPEN.
- **Problem.** Absences are stored as evidence even when they change nothing. `record_detection` reopens a resolved finding only if the detection is not older than the latest conclusive absence. One absence dated far in the future, for example from a source with a wrong clock, blocks reopening until that date. `last_seen` has the same exposure.
- **Recommendation for ARGUS-004.** Ingestion should reject or quarantine any `observed_at` later than the database clock plus a small tolerance (for example, 5 minutes), and record a security event. Collection runs should take `started_at` from the database default and never from the caller, because REV-DATABASE-005 now depends on that time.
