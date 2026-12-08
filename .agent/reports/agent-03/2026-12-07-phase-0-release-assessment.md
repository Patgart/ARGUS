# Agent 03 · Phase 0 release assessment · 2026-12-07

## Release decision

`RELEASE_BLOCKED`. Reviewed the shared draft tip `2db5d3d`, the local independent review `0ea60e7`, and the submitted broker and job patches. Verified that [PR #1](https://github.com/Patgart/ARGUS/pull/1) remains an unmerged draft for hosted evidence. The [release record](../../../docs/governance/releases/phase-0-foundation.md) lists the evidence and required closure steps.

GitHub confirmed green backend, frontend and Compose jobs, the supply-chain scan and the presence of the runtime SBOM artifact at `2db5d3d`. Agent 03 also passed the local mocked recovery preflight at `0ea60e7`. Local broker, monitoring and database recovery drills are attributed to the development and independent review reports.

## Review dispositions

- [ACC-0004](../../../docs/governance/acceptance/ACC-0004-broker-privileges.md): conditionally accept the isolated broker revision 3 and authorise integration. Close the security findings on the shared tree after the merged-candidate smoke and failure checks.
- [ACC-0005](../../../docs/governance/acceptance/ACC-0005-prometheus-lts.md): close the stock Prometheus review and image gate at the verified draft revision. Repeat the gate for the final candidate and check actual volumes before any existing deployment changes versions.
- [ACC-0006](../../../docs/governance/acceptance/ACC-0006-recovery-tooling.md): credit database rehearsals and the local preflight. Agent 02 reviews and integrates the recovery safety follow-up. Staged full-stack evidence remains open.
- [ACC-0007](../../../docs/governance/acceptance/ACC-0007-job-contract.md): return implementation for changes. Close exhausted runs correctly, prevent persisted provider or exception text, and demonstrate bounded redelivery with a worker killed during a synthetic task.
- [ACC-0003](../../../docs/governance/acceptance/ACC-0003-synthetic-inventory.md) still covers the isolated inventory fixture service. The maintainer's DEC-0001 baseline sign-off gates its integration.

## Recommended sequence

1. Agent 02 reviews and integrates `535d2dc` and integrates the exact approved broker revision with the updated runbook. Freeze one commit in the existing validation draft, rerun hosted quality and image checks, and retain the scans and SBOMs. Agent 01 checks the integrated runtime changes independently.
2. The maintainer establishes authorised staging, records the ADR 0004 baseline decision and clears distribution licensing for the candidate. Agent 02 and Agent 01 then test staged OIDC and TLS, egress, upgrade, rollback, restore and rotation. Verify broker durable state or the documented drain and rebuild scope. Update the release decision against that exact commit.
3. Keep the Phase 1 job changes isolated while resolving the open findings. After baseline sign-off, integrate the fixture service and deliver one permissioned inventory view with source and run provenance. Exercise scheduled collection only after the worker retry and recovery checks pass.

Publication, PR merge and production deployment require their existing authorisations. The phased roadmap scope is unchanged.
