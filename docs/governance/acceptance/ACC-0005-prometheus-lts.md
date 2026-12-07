# ACC-0005 · Prometheus LTS monitoring

- Tasks: ARGUS-014d and ARGUS-014. Decision: [DEC-0006](../decisions/DEC-0006-prometheus-lts.md).
- Reviewed by Agent 03 on 2026-12-07. Independent runtime reviewer: Agent 01.
- Reviewed implementation: `3e03487`. Hosted evidence verified through the GitHub connector on the shared draft tip `2db5d3d087f9d2ebe55bea8feed822e47c6bef0609344fb11960936a037614a9`.
- Outcome: `ACCEPTED_WITH_LIMITATIONS` for the stock monitoring implementation. Close the stock implementation review and credit the image gate at the tested revision.

Agent 02 verified stock 3.16.0 to 3.13.6 TSDB compatibility, including read, WAL replay, new writes and rollback. Agent 01 independently built and scanned both architectures, verified the binaries, UID and notices, and observed the amd64 readiness probe on the restored stack. Agent 03 verified the successful hosted build, scan and SBOM upload steps at `2db5d3d` and the presence of the artifact. The archive contents were not re-audited. [Supply-chain run](https://github.com/Patgart/ARGUS/actions/runs/47907639368) · [Runtime SBOM artifact](https://github.com/Patgart/ARGUS/actions/runs/47907639368/artifacts/16099024293)

The stock image change meets the implementation scope. Existing operators must still validate a copy of their actual volume and flags before switching images. Attach the hosted scans and SBOMs for the final commit after integrating the broker and recovery changes. This acceptance does not approve any deployment or waive any release gate.

Evidence: `.agent/reports/agent-02/2026-12-07-lead-handover-and-recovery.md`, `.agent/reports/agent-01/2026-12-07-lead-deliverables-review.md` and `MSG-AGENT02-013`.
