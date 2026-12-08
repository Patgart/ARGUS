# SPDX-License-Identifier: AGPL-3.0-only
# Prometheus 3.13.6 LTS (DEC-0006, ARGUS-014d): checksum-verified upstream release binaries on
# the digest-pinned upstream image. The unpack stages run on the build platform and the final
# stage executes nothing, so both architectures build without emulation.
ARG PROMETHEUS_BASE=prom/prometheus:v3.16.0@sha256:e04987641b57704f408e31f6373ba4138ecf27cb4a165d24aabb6c38fddd0f06
ARG TARGETARCH

FROM --platform=$BUILDPLATFORM ${PROMETHEUS_BASE} AS unpack-amd64
USER root
ADD --checksum=sha256:19b5624e7a7af7459131b8187264e2bc9a00babc5400b556c73134307985e7af https://github.com/prometheus/prometheus/releases/download/v3.13.6/prometheus-3.13.6.linux-amd64.tar.gz /tmp/release.tar.gz
RUN mkdir /release && tar -xzf /tmp/release.tar.gz -C /release --strip-components=1

FROM --platform=$BUILDPLATFORM ${PROMETHEUS_BASE} AS unpack-arm64
USER root
ADD --checksum=sha256:a7e2f34954168058fc467c2312a5cf4a740152a0728ad845b2eaaa53decb3c7a https://github.com/prometheus/prometheus/releases/download/v3.13.6/prometheus-3.13.6.linux-arm64.tar.gz /tmp/release.tar.gz
RUN mkdir /release && tar -xzf /tmp/release.tar.gz -C /release --strip-components=1

FROM unpack-${TARGETARCH} AS release
FROM ${PROMETHEUS_BASE}
LABEL org.opencontainers.image.version="3.13.6"
COPY --from=release /release/prometheus /bin/prometheus
COPY --from=release /release/promtool /bin/promtool
COPY --from=release /release/LICENSE /usr/share/doc/prometheus/LICENSE
COPY --from=release /release/NOTICE /usr/share/doc/prometheus/NOTICE
USER nobody
