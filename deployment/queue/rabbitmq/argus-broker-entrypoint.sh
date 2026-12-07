#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Render RabbitMQ definitions for the application account and start the upstream entrypoint.
# The definitions are imported on every boot, so a rotated password and the least-privilege
# account settings also apply to existing broker volumes (ARGUS-023). Definition imports
# never revoke grants, so once the node is up this script removes the account's grants on
# every other vhost (REV-SECURITY-011) and only then marks the broker ready for clients.
set -eu

user="${ARGUS_BROKER_USER:-argus}"
vhost="${ARGUS_BROKER_VHOST:-argus}"
dir=/run/argus-broker

if [ "$(id -u)" = 0 ]; then
  : "${ARGUS_BROKER_PASSWORD:?ARGUS_BROKER_PASSWORD is required}"
  case "$user$vhost" in
    *[!A-Za-z0-9_.-]*) echo "broker user and vhost must match [A-Za-z0-9_.-]+" >&2; exit 64 ;;
  esac

  # rabbit_password_hashing_sha256: base64(salt || sha256(salt || password)). The password is
  # read from the environment through a pipe and never appears in a process argument list.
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
  rm -f "$dir/reconciled"
  chown -R rabbitmq:rabbitmq "$dir"
  if [ "${1:-}" != rabbitmq-server ]; then
    exec docker-entrypoint.sh "$@"
fi
# Supervise as the broker user: without CAP_KILL, root cannot signal the server it starts.
find /var/lib/rabbitmq \! -user rabbitmq -exec chown rabbitmq '{}' +
exec su-exec rabbitmq "$0" "$@"
fi

docker-entrypoint.sh "$@" &
server=$!
trap 'kill -TERM "$server" 2>/dev/null || true' TERM INT

ctl() { rabbitmqctl -q "$@"; }

# Print "vhost" for every grant of $user outside $vhost. $1 selects the listing command.
foreign_vhosts() {
  ctl "$1" --no-table-headers "$user" | cut -f1 | grep -vxF "$vhost" | grep -v '^$' || true
}

reconcile() {
  attempts=0
  until ctl await_startup --timeout 10 >/dev/null 2>&1; do
    kill -0 "$server" 2>/dev/null || return 1
    attempts=$((attempts + 1))
    [ "$attempts" -lt 60 ] || return 1
    sleep 2
  done
  for other in $(foreign_vhosts list_user_permissions); do
    echo "argus-broker: revoking $user permissions on vhost $other" >&2
    ctl clear_permissions -p "$other" "$user"
  done
  for other in $(foreign_vhosts list_user_topic_permissions); do
    echo "argus-broker: revoking $user topic permissions on vhost $other" >&2
    ctl clear_topic_permissions -p "$other" "$user"
  done
  [ -z "$(foreign_vhosts list_user_permissions)$(foreign_vhosts list_user_topic_permissions)" ]
}

if reconcile; then
  touch "$dir/reconciled"
else
  # Fail closed: never serve clients with grants outside the ARGUS vhost.
  echo "argus-broker: could not restrict $user to vhost $vhost; stopping" >&2
  kill -TERM "$server" 2>/dev/null || true
  wait "$server" || true
  exit 1
fi

status=0
while kill -0 "$server" 2>/dev/null; do
  wait "$server" && status=0 || status=$?
done
exit "$status"
