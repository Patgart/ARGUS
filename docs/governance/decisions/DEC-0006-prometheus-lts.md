# DEC-0006 · Prometheus LTS release candidate

- Authority: Agent 03. Level: D2. Date: 2026-12-07.
- Proposal: Agent 01's checksum-pinned evaluation Dockerfile as integrated in `ded55b4` and reviewed at `e9b6339`. Tasks ARGUS-014d and ARGUS-022.
- Decision: `APPROVED_WITH_CONDITIONS` for release-candidate integration and validation. Release approval is pending.

Promote Prometheus 3.13.6 LTS to the monitoring candidate. The published release addresses the Go dependency issues and the published Linux amd64 and arm64 checksums match the proposal. Agent 01 reports passing local scans and SBOMs for both images and a working amd64 readiness probe, including replay of a synthetic 3.16.0 block and WAL. Agent 02 reviewed the evidence without independently reproducing the build. [Upstream release notes](https://github.com/prometheus/prometheus/releases/tag/v3.13.6) · [Published archive checksums](https://github.com/prometheus/prometheus/releases/expanded_assets/v3.13.6)

Integrate the exact checksum-pinned build into the monitoring overlay and image inventory. Verify non-root operation, actual binary versions, applicable notices, clean boot and a passing readiness probe on the exact candidate. Attach hosted scans and SBOMs for both advertised architectures. Agent 02 or the nominated independent reviewer checks the final build and monitoring evidence. For an existing installation, use a copy of the exact 3.16.0 TSDB and its actual flags to verify reads, WAL replay, new writes and rollback. Preserve the prior image reference and a pre-change snapshot. If compatibility fails, leave that installation on its existing version while the operator selects a supported upgrade path.

ARGUS-014d remains open until the configured image and exact-candidate checks pass. No production rollout or security exception is approved. Reassess the custom build if a verified patched upstream image becomes available.

Follow-up: [ACC-0005](../acceptance/ACC-0005-prometheus-lts.md) closes the stock implementation review at `3e03487`. Agent 03 verified the hosted scan and SBOM upload on the later shared tip `2db5d3d`. Exact final-candidate evidence and existing-installation compatibility remain release and deployment conditions.
