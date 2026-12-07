# Development instructions

Read README.md, ARCHITECTURE.md, DEVELOPMENT.md, SECURITY.md, the relevant ADRs, BACKLOG.md and PROJECT_STATUS.md before changing the project. Inspect existing behaviour and reuse existing logic. Maintain backwards compatibility where practical. Update tests and documentation when behaviour changes. Record significant architecture decisions in a new ADR.

Make reversible technical decisions independently within the architecture. Maintain the backlog and update PROJECT_STATUS.md when work is complete. Record verified results, failures, open prerequisites and limitations. Use synthetic fixtures for integrations. Keep secrets out of code, logs, fixtures and documentation. Production changes require explicit authorisation.

Use Conventional Commits and the branch conventions in CONTRIBUTING.md.

Several development agents work on ARGUS. Follow the coordination protocol in [.agent/README.md](.agent/README.md): check the task board and messages before starting, claim tasks and migration revisions, and record review findings in `.agent/REVIEW_REGISTER.md`.
