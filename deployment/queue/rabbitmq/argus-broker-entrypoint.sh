#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Start RabbitMQ so that the ARGUS application account never holds grants outside its vhost
# while clients can connect (ARGUS-023, REV-SECURITY-011, DEC-0004 revision 3).
#
# 1. As root: render boot-time definitions (one untagged account, one vhost, one grant).
# 2. As the broker user, with AMQP listeners disabled: boot the node, delete the application
#    account (which drops every permission and topic permission it holds on any vhost), and
#    stop the node. Definition imports never revoke grants, so deletion is the only
#    unambiguous reset; it works for any vhost name the broker accepts.
# 3. Boot normally. The definitions recreate the account with exactly the declared grant
#    before the listeners open. Verify the grants by exact comparison, then mark the broker
#    ready. Any error in any step stops the broker (fail closed).
set -eu

user="${ARGUS_BROKER_USER:-argus}"
vhost="${ARGUS_BROKER_VHOST:-argus}"
dir=/run/argus-broker
tab="$(printf '\t')"

log() { echo "argus-broker: $*" >&2; }

if [ "$(id -u)" = 0 ]; then
  : "${ARGUS_BROKER_PASSWORD:?ARGUS_BROKER_PASSWORD is required}"
  case "$user$vhost" in
    *[!A-Za-z0-9_.-]*) log "user and vhost must match [A-Za-z0-9_.-]+"; exit 64 ;;
  esac

  # rabbit_password_hashing_sha256: base64(salt || sha256(salt || password)). The password
  # reaches openssl through a pipe and never appears in a process argument list.
  umask 077
  mkdir -p "$dir"
  rm -f "$dir/reconciled"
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
  if [ "${1:-}" != rabbitmq-server ]; then
    exec docker-entrypoint.sh "$@"
  fi
  find /var/lib/rabbitmq \! -user rabbitmq -exec chown rabbitmq '{}' +
  # Supervise as the broker user: without CAP_KILL, root cannot signal the server it starts.
  exec su-exec rabbitmq "$0" "$@"
fi

server=
stop_server() {
  if [ -n "$server" ] && kill -0 "$server" 2>/dev/null; then
    kill -TERM "$server" 2>/dev/null || true
    wait "$server" 2>/dev/null || true
  fi
}
fail() {
  log "$*; stopping"
  stop_server
  exit 1
}
on_term() {
  if [ -n "$server" ] && kill -0 "$server" 2>/dev/null; then
    kill -TERM "$server" 2>/dev/null || true
    wait "$server" && exit 0 || exit $?
  fi
  exit 0
}
trap on_term TERM INT

# Wait until the node answers CLI requests or the server exits.
await_node() {
  attempts=0
  until rabbitmqctl -q await_startup --timeout 10 >/dev/null 2>&1; do
    kill -0 "$server" 2>/dev/null || return 1
    attempts=$((attempts + 1))
    [ "$attempts" -lt 60 ] || return 1
    sleep 2
  done
}

# Closed boot. No AMQP listener is started.
RABBITMQ_SERVER_ADDITIONAL_ERL_ARGS="${RABBITMQ_SERVER_ADDITIONAL_ERL_ARGS:-} -rabbit tcp_listeners []" \
  docker-entrypoint.sh "$@" &
server=$!
await_node || fail "closed boot did not start"
users=$(rabbitmqctl -q list_users --no-table-headers) || fail "cannot list users"
if printf '%s\n' "$users" | grep -q "^$user$tab"; then
  rabbitmqctl -q delete_user "$user" || fail "cannot reset $user"
  log "reset $user to remove grants outside vhost $vhost"
fi
rabbitmqctl -q stop || fail "cannot stop the closed boot"
wait "$server" || true
server=

# Normal boot; the definitions recreate the account before listeners open.
docker-entrypoint.sh "$@" &
server=$!
await_node || fail "broker did not start"
permissions=$(rabbitmqctl -q list_user_permissions --no-table-headers "$user") \
  || fail "cannot list permissions of $user"
topics=$(rabbitmqctl -q list_user_topic_permissions --no-table-headers "$user") \
  || fail "cannot list topic permissions of $user"
expected="$vhost$tab.*$tab.*$tab.*"
[ "$permissions" = "$expected" ] || fail "unexpected permissions for $user"
[ -z "$(printf '%s' "$topics" | tr -d '[:space:]')" ] || fail "unexpected topic permissions for $user"
touch "$dir/reconciled"
log "$user is limited to vhost $vhost"

status=0
while kill -0 "$server" 2>/dev/null; do
  wait "$server" && status=0 || status=$?
done
exit "$status"
