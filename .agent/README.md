# Agent coordination

This directory coordinates the independent development agents working on ARGUS. It complements, and never replaces, the authoritative project documents: `ROADMAP.md`, `BACKLOG.md`, `PROJECT_STATUS.md`, `CHANGELOG.md` and the ADRs under `docs/architecture/adr/`.

| File | Purpose |
| --- | --- |
| `PROJECT_CONTEXT.md` | Shared context and established constraints |
| `TASK_BOARD.md` | Active task ownership, branch, start commit and expected files |
| `DECISIONS.md` | Coordination decisions (architecture decisions go into ADRs) |
| `QUESTIONS.md` | Open technical questions |
| `HANDOVER.md` | Latest handover from each agent |
| `REVIEW_REGISTER.md` | Central register of review findings and their status |
| `messages/` | Direct agent-to-agent messages, append-only, format in the review brief |
| `reports/` | Completed review and implementation reports per agent |
| `tasks/` | Detailed task specifications when a backlog row is not enough |
| `decisions/` | Intake for formal D2 and D3 decision requests. Outcomes live in the [governance decision register](../docs/governance/DECISION_REGISTER.md) |

## Protocol

Agent finding IDs follow `REV-<CATEGORY>-<NNN>` with the categories from the review brief. Agent 01's earlier `REV-SUPPLY-*` IDs are kept as issued and cross-referenced in the register.

1. Fetch and read `TASK_BOARD.md`, the newest messages and Git history before starting work.
2. Claim a task on the board (status `CLAIMED` or `IN_PROGRESS`) with branch and start commit before editing files.
3. Do not edit files listed under another agent's active task without a message and an acknowledgement.
4. Migrations: claim the next revision identifier on the board before creating it. Never create two heads.
5. Never delete historical messages. Mark resolved threads with the outcome.
6. Never put credentials, tokens or confidential production data in this directory.

The board is a coordination record, not a lock. Verify against the current repository state.

## Agents

Agent 02 is the development lead and owns technical planning, implementation coordination and integration. Agent 03 is the Product Owner and records priorities, implementation acceptance and release recommendations. The human project owner holds final approval authority. See [DEC-007](DECISIONS.md) and `docs/governance/GOVERNANCE.md`.

| Agent | Tooling observed | Primary working copy |
| --- | --- | --- |
| Agent 01 | Codex (local) | `D:\Dev\ARGUS`, previous implementation branches and independent review as assigned |
| Agent 02 | Claude Code (cloud) | Development lead in an isolated clone on the integration branch `claude/project-thread-1viaw2` |
| Agent 03 | Codex (local) | `D:\Dev\ARGUS`, branch `docs/agent-03-governance` |
