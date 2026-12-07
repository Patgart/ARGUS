# SPDX-License-Identifier: AGPL-3.0-only
FROM rabbitmq:4.2.9-alpine@sha256:260a1a45e055e8481ca5665bc4468e94b094200f6a58f11e3be0839adf702011 AS rabbitmq-runtime
RUN apk add --no-cache --upgrade busybox busybox-binsh libcrypto3 libssl3 ssl_client
COPY --chmod=0644 rabbitmq/30-argus.conf /etc/rabbitmq/conf.d/30-argus.conf
COPY --chmod=0755 rabbitmq/argus-broker-entrypoint.sh /usr/local/bin/argus-broker-entrypoint
ENTRYPOINT ["argus-broker-entrypoint"]
CMD ["rabbitmq-server"]

FROM redis:8.6.9-alpine@sha256:3e3576123ca0856a7060fae01421178e45f9965ebff00b012a934b2f34995e00 AS redis-runtime
RUN apk add --no-cache --upgrade busybox busybox-binsh ssl_client
