#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Render RabbitMQ definitions for the application account, then hand over to the upstream
# entrypoint. The definitions are imported on every boot, so a rotated password and the
# least-privilege account settings also apply to existing broker volumes (ARGUS-023).
set -eu

: "${ARGUS_BROKER_PASSWORD:?ARGUS_BROKER_PASSWORD is required}"
user="${ARGUS_BROKER_USER:-argus}"
vhost="${ARGUS_BROKER_VHOST:-argus}"
case "$user$vhost" in
  *[!A-Za-z0-9_.-]*) echo "broker user and vhost must match [A-Za-z0-9_.-]+" >&2; exit 64 ;;
esac

# rabbit_password_hashing_sha256: base64(salt || sha256(salt || password)). The password is
# read from the environment through a pipe and never appears in a process argument list.
dir=/run/argus-broker
umask 077
mkdir -p "$dir"
head -c 4 /dev/urandom > "$dir/salt"
hash=$(
  { cat "$dir/salt"; printf '%s' "$ARGUS_BROKER_PASSWORD"; } | openssl dgst -sha256 -binary \
    | cat "$dir/salt" - | openssl base64 -A
)
rm -f "$dir/salt"

cat > "$dir/definitions.json" <<JSON
{
  "users": [
    {"name": "$user", "password_hash": "$hash",
     "hashing_algorithm": "rabbit_password_hashing_sha256", "tags": []}
  ],
  "vhosts": [{"name": "$vhost"}],
  "permissions": [
    {"user": "$user", "vhost": "$vhost", "configure": ".*", "write": ".*", "read": ".*"}
  ]
}
JSON
chown -R rabbitmq:rabbitmq "$dir"

exec docker-entrypoint.sh "$@"
