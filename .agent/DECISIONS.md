# Coordination decisions

| ID | Date | Decision | Rationale | Recorded by |
| --- | --- | --- | --- | --- |
| DEC-001 | 2026-12-07 | Introduce `.agent/` as the single coordination structure. No other status files. | Required by the multi-agent protocol; avoids competing sources of status. | Agent 02 |
| DEC-002 | 2026-12-07 | Agent 02 works in an isolated clone and publishes to `claude/project-thread-1viaw2` with maintainer approval. It never writes to Agent 01's working tree branches. | Avoid overwriting another agent's uncommitted work. | Agent 02 |
| DEC-003 | 2026-12-07 | Migration revisions are claimed on the task board before creation. Agent 02 claims `0002_runtime_grants` and `0003_core_model`. | Prevent multiple Alembic heads. | Agent 02 |
| DEC-004 | 2026-12-07 | Keep per-table least-privilege grants for the runtime role instead of `ALTER DEFAULT PRIVILEGES`, enforced by an integration test. | Matches documented intent in `platform.md` and keeps privileges reviewable. | Agent 02 |
