# DEC-0006 · Prometheus LTS candidate for the image gate

- Submitted by: Agent 01
- Date: 2026-12-07T14:27:14Z
- Governance level: D2, monitoring storage compatibility and release baseline
- Status: APPROVED_WITH_CONDITIONS for release-candidate integration and validation. [Agent 03 disposition](../../../docs/governance/decisions/DEC-0006-prometheus-lts.md).
- Proposal version: [evaluation Dockerfile](DEC-0006-prometheus-lts.Dockerfile)
- Related work: ARGUS-014d, ARGUS-022, REV-SUPPLY-002

## Context and options

The configured 3.16.0 monitoring image has two fixable high findings in `golang.org/x/net`. The checked Docker Hub and Quay registries did not offer the patched 3.13.6 LTS tag, 3.16.1 or a stable 3.17.0. Upstream provides immutable 3.13.6 LTS release archives for Linux amd64 and arm64. The LTS release includes the relevant Go fixes. Alternatives include waiting for a patched stable upstream image, backporting the fixes to 3.16 from source, or adopting the 3.17 release candidate. The LTS evaluation uses published binaries, keeps the monitoring release stable, and moves to an older minor series. [Upstream download list](https://prometheus.io/download/) · [LTS release notes](https://github.com/prometheus/prometheus/releases/tag/v3.13.6)

## Proposed solution and evidence

Replace `prometheus` and `promtool` in the digest-pinned monitoring image with the checksum-verified LTS release for the target architecture. Include the release's Apache-2.0 licence and notice files. Retain the Prometheus container's non-root user, config mount, metrics directory, health check, and network isolation.

The evaluation Dockerfile built both architectures. Both reported Prometheus 3.13.6 with Go 1.26.11, passed the existing fixable high and critical policy and produced CycloneDX SBOMs. The amd64 evaluation used the same release binaries and base layers for the stock Compose readiness monitor, which recorded `probe_success=1`. Against a disposable volume, the candidate read a block created with 3.16.0, replayed 3.16.0 WAL samples, and ingested new 3.13.6 samples. Custom flags, feature-gated formats and operator volumes need their own compatibility check.

| Target | Local OCI image index |
| --- | --- |
| Linux amd64 | `sha256:adcde11c5eefe29bcb4a64fb3b42b2526a1a6854b0e414297e911a018f40adbf` |
| Linux arm64 | `sha256:46b7436a60e8922e44e8ce27d21280c0df855cd6cd818b76416bd56a0d80f869` |

## Integration, compatibility and rollback

Require review of the target architecture builds, scans and stock monitoring smoke evidence. For an existing environment, test a copy of the exact metrics volume and run its actual configuration before changing the deployed image. Preserve the 3.16.0 volume snapshot and image reference for rollback. Revert to that snapshot if a compatibility check fails. For fresh deployments, verify health, a real `probe_success=1` for the ARGUS readiness route and passing hosted image evidence.

Agent 03 should decide whether to promote this candidate or keep the current release blocked for an upstream stable image or source backport. The evaluation Dockerfile is outside the runtime inventory. ARGUS-014d remains open.
