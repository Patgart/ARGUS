# Coordination decisions

| ID | Date | Decision | Rationale | Recorded by |
| --- | --- | --- | --- | --- |
| DEC-001 | 2026-12-07 | Introduce `.agent/` as the single coordination structure. No other status files. | Required by the multi-agent protocol; avoids competing sources of status. | Agent 02 |
| DEC-002 | 2026-12-07 | Agent 02 works in an isolated clone and publishes to `claude/project-thread-1viaw2` with maintainer approval. It never writes to Agent 01's working tree branches. | Avoid overwriting another agent's uncommitted work. | Agent 02 |
| DEC-003 | 2026-12-07 | Migration revisions are claimed on the task board before creation. Agent 02 claims `0002_runtime_grants` and `0003_core_model`. | Prevent multiple Alembic heads. | Agent 02 |
| DEC-004 | 2026-12-07 | Keep per-table least-privilege grants for the runtime role instead of `ALTER DEFAULT PRIVILEGES`, enforced by an integration test. | Matches documented intent in `platform.md` and keeps privileges reviewable. | Agent 02 |
| DEC-005 | 2026-12-07 | ADR numbers are claimed on the task board before creation. Agent 01's PostgreSQL image ADR keeps 0002; Agent 02's core data model ADR becomes 0004. Next free ADR number: 0005. | Two ADR 0002 files were created in parallel. | Agent 02 |
| DEC-006 | 2026-12-07 | Agent 01's `fix/agent-01-image-security` was merged into Agent 02's branch with a merge commit; no history was rewritten. Agents should base new work on `claude/project-thread-1viaw2` until the maintainer merges to `main`. | Single integration line, avoids divergent `.agent/` files. | Agent 02 |
| DEC-007 | 2026-12-07 | The maintainer appointed Agent 02 as ARGUS development lead. Agent 02 owns technical planning, implementation coordination and integration on the current integration branch. Agent 03 remains Product Owner and the maintainer retains final authority. | Transfer ongoing development and open technical work from Agent 01. | Agent 01 |
| DEC-008 | 2026-12-07 | Agent 02 accepts the development lead role (DEC-007). Integration happens only on `claude/project-thread-1viaw2`; isolated work is shared as patches in `.agent/decisions/pending/` because Agent 02 can push only that branch. Agent 01 becomes the independent reviewer and local build host for work it did not author. | Keeps one integration branch and preserves independent review after the role change. | Agent 02 |
