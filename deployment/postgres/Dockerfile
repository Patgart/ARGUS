# SPDX-License-Identifier: AGPL-3.0-only
FROM golang:1.26.11-bookworm@sha256:ea47ee45f1284d60f9cc09cb2c3bb4f508c256b640bd8bb30342ff13d1adcb52 AS gosu-build
ENV CGO_ENABLED=0 GOTOOLCHAIN=local
WORKDIR /src

# The upstream release binaries use Go 1.24.6. Build the verified source with a patched toolchain.
ADD https://github.com/tianon/gosu.git#29b939aa5bd4dc588af765b8248f6e39150d2565 /src/
RUN go mod download \
    && go mod verify \
    && go build -buildvcs=false -mod=readonly -trimpath -o /out/gosu . \
    && mkdir /out/licenses \
    && cp LICENSE /out/licenses/gosu \
    && cp "$(go list -m -f '{{.Dir}}' github.com/moby/sys/user)/LICENSE" /out/licenses/moby-sys-user \
    && cp "$(go list -m -f '{{.Dir}}' golang.org/x/sys)/LICENSE" /out/licenses/go-x-sys \
    && cp "$(go env GOROOT)/LICENSE" /out/licenses/go

FROM pgvector/pgvector:0.8.7-pg17@sha256:b513c48566e4777cd3370451400000c78eda6a08131d68f4c31d4a76f27bd8fd
ENV GOSU_VERSION=1.20
RUN apt-get update -o APT::Update::Error-Mode=any \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends --only-upgrade \
        libpam-modules libpam-modules-bin libpam-runtime libpam0g libzstd1 zlib1g zstd \
    && rm -rf /var/lib/apt/lists/*
COPY --from=gosu-build /out/gosu /usr/local/bin/gosu
COPY --from=gosu-build /out/licenses/ /usr/local/share/doc/gosu/
