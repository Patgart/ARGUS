#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Rotate the PostgreSQL runtime (argus) and migration (argus_migrator) passwords (ARGUS-027).
# Prepare the new environment before updating the database. Keep it if the outcome is uncertain.
# Passwords never appear in a command line: they travel through the environment and psql's
# \getenv.
#
# Usage: scripts/rotate-db-passwords.sh
# Set ARGUS_COMPOSE to select overlays, as for scripts/backup.sh.
set -eu
cd "$(dirname "$0")/.."
compose=${ARGUS_COMPOSE:-docker compose}
umask 077
[ -f .env ] && [ -r .env ] || { echo "rotate: .env is missing or unreadable" >&2; exit 1; }
for key in ARGUS_DB_PASSWORD ARGUS_MIGRATION_PASSWORD; do
  if [ "$(grep -c "^$key=" .env || true)" -ne 1 ]; then
    echo "rotate: .env must contain exactly one $key assignment" >&2
    exit 1
  fi
done
# Compose must read these values from .env, including when the caller's shell loaded old values.
unset ARGUS_DB_PASSWORD ARGUS_MIGRATION_PASSWORD

ARGUS_NEW_DB_PASSWORD=$(openssl rand -hex 32)
ARGUS_NEW_MIGRATION_PASSWORD=$(openssl rand -hex 32)
export ARGUS_NEW_DB_PASSWORD ARGUS_NEW_MIGRATION_PASSWORD

tmp=$(mktemp .env.rotate.XXXXXX)
trap 'rm -f -- "$tmp"' EXIT
# Read the new values from the environment, keeping them out of external command arguments.
awk '
  /^ARGUS_DB_PASSWORD=/ { print "ARGUS_DB_PASSWORD=" ENVIRON["ARGUS_NEW_DB_PASSWORD"]; next }
  /^ARGUS_MIGRATION_PASSWORD=/ {
    print "ARGUS_MIGRATION_PASSWORD=" ENVIRON["ARGUS_NEW_MIGRATION_PASSWORD"]; next
  }
  { print }
' .env > "$tmp"

trap 'echo "rotate: incomplete rotation; the prepared credentials remain in $tmp" >&2' EXIT
$compose --env-file .env exec -T -e ARGUS_NEW_DB_PASSWORD -e ARGUS_NEW_MIGRATION_PASSWORD argus-db \
  psql -U postgres -d postgres -v ON_ERROR_STOP=1 -1 -q -f - <<'SQL'
\getenv app ARGUS_NEW_DB_PASSWORD
\getenv migration ARGUS_NEW_MIGRATION_PASSWORD
ALTER ROLE argus PASSWORD :'app';
ALTER ROLE argus_migrator PASSWORD :'migration';
SQL

unset ARGUS_NEW_DB_PASSWORD ARGUS_NEW_MIGRATION_PASSWORD
mv "$tmp" .env
trap - EXIT

$compose --env-file .env up -d --wait
$compose --env-file .env exec -T argus-backend python -m argus.probe ready
echo "rotate: database passwords rotated and services recreated"
