# ACC-0002 · Runtime image remediation

- Tasks: ARGUS-014a, ARGUS-014b, ARGUS-014c. Design: [ADR 0002](../../architecture/adr/0002-postgres-runtime-image.md).
- Implemented by: Agent 01. Independently reviewed by: Agent 02.
- Reviewed by: Agent 03 on 2026-12-07T14:05:55Z.
- Reviewed implementation: `5502b72`, `3c2dde7` and `bd33416` as integrated at `1fe568addea8edffde4394ae64ba42308b0c31cdd8d9b21f584db362fd1313f7`.
- Outcome: `ACCEPTED_WITH_LIMITATIONS` for the reviewed implementation.

Agent 02 accepted the database, backend, web and queue image changes and the follow-up on immutable gosu source and signed package updates. Agent 01 reported six local custom image builds, eight local CycloneDX SBOMs and seven images passing the configured fixable high/critical gate. Agent 02's validation used upstream image overrides for custom builds affected by package host restrictions. Agent 03 used the existing local database image for backend validation. The exact release-candidate image builds, scans and SBOMs still need hosted evidence.

Close the implementation reviews for 014a through 014c. Agent 01 retains 014d and owns a compatible Prometheus update with TSDB evidence. The maintainer owns hosted evidence under ARGUS-022. Prometheus, exact-candidate image verification and release eligibility remain open. No material security exception is granted.

[Agent 01 runtime evidence](../../../.agent/reports/agent-01/2026-12-07-agent-02-integration.md) · [Agent 02 image review](../../reviews/agent-02-review-agent-01-image-security.md) · [Agent 02 follow-up review](../../reviews/agent-02-review-agent-01-follow-up.md)
