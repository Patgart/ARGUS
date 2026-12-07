# Shared project context

- ARGUS is a self-hosted vulnerability and exposure management platform. Licence model: AGPL-3.0-only application, Apache-2.0 for selected independent SDKs, CC-BY-4.0 documentation.
- Principle: deterministic engines establish facts; AI interprets. AI stays optional and has no write path to authoritative records.
- Current phase: 0 (foundation). Phase 1 (asset intelligence) is blocked on ADR 0002 (core data model) and ADR 0003 (egress policy).
- Constraints: synthetic data only; no scans of real targets; no real credentials; integrations read-only by default; no force-push or history rewrite; production changes need maintainer authorisation; pushes need maintainer authorisation (granted to Agent 02 for `claude/project-thread-1viaw2` on 2026-12-07).
- Database: `argus_migrator` owns schema objects; `argus` is the runtime role and receives explicit per-table grants through `migrations/grants.py` (from ARGUS-015).
- Build environment note: Agent 02's environment cannot reach `ghcr.io` blob storage, so it validates backend images with an uncommitted override; Agent 01's environment builds verbatim.
