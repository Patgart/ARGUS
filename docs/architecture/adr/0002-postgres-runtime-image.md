# ADR 0002 · Build the PostgreSQL privilege helper from verified source

Status: accepted on 2026-12-07 for ARGUS-014.

The pinned PostgreSQL 17 and pgvector 0.8.7 image ships gosu 1.19 built with Go 1.24.6. Image scanning identifies CVE-2025-68121 in that build. The advisory affects the Go TLS implementation. The gosu maintainer describes gosu as a local privilege switcher with no TLS support. Upstream gosu 1.20 updates its local user lookup dependency, but its release binaries still use Go 1.24.6. [Go advisory](https://pkg.go.dev/vuln/GO-2026-4337) · [gosu security policy](https://github.com/tianon/gosu/blob/1.20/SECURITY.md) · [gosu 1.20 release](https://github.com/tianon/gosu/releases/tag/1.20)

Build gosu 1.20 with a digest-pinned Go 1.26.11 toolchain, a checksum-verified source archive, and upstream module checksums. Copy the executable and licences into the pinned pgvector image. Upgrade only the affected PAM and compression packages to explicit versions from signed Debian repositories. This keeps the PostgreSQL entrypoint, privileges, PostgreSQL major version, extension version, and data directory layout. The toolchain remains in the build stage. Compose gives the image a local project tag and CI builds and scans it alongside the other runtime images.

An upstream pgvector image containing the patches is the preferred replacement when verified. The local build adds a toolchain, source and package versions to maintain and requires a fresh deployment image build. Refresh the package pins when Debian supersedes them and rerun the image scan. Existing deployments should use their normal database backup and service recreation procedure. This image change requires no data migration.

Independent review should verify source and licence provenance, fresh database bootstrap, migration and reuse of a PostgreSQL 17 volume, and the final image scan. Remaining base-image findings stay under ARGUS-014.
