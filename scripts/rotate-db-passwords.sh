#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Rotate the PostgreSQL runtime (argus) and migration (argus_migrator) passwords (ARGUS-027).
# New passwords go to the database first, then to .env, then the services are recreated.
# Passwords never appear in a command line: they travel through the environment and psql's
# \getenv.
#
# Usage: scripts/rotate-db-passwords.sh
# Set ARGUS_COMPOSE to select overlays, as for scripts/backup.sh.
set -eu
cd "$(dirname "$0")/.."
compose=${ARGUS_COMPOSE:-docker compose}
umask 077
[ -f .env ] || { echo "rotate: .env not found" >&2; exit 1; }

ARGUS_NEW_DB_PASSWORD=$(openssl rand -hex 32)
ARGUS_NEW_MIGRATION_PASSWORD=$(openssl rand -hex 32)
export ARGUS_NEW_DB_PASSWORD ARGUS_NEW_MIGRATION_PASSWORD

$compose exec -T -e ARGUS_NEW_DB_PASSWORD -e ARGUS_NEW_MIGRATION_PASSWORD argus-db \
  psql -U postgres -d postgres -v ON_ERROR_STOP=1 -q <<'SQL'
\getenv app ARGUS_NEW_DB_PASSWORD
\getenv migration ARGUS_NEW_MIGRATION_PASSWORD
ALTER ROLE argus PASSWORD :'app';
ALTER ROLE argus_migrator PASSWORD :'migration';
SQL

# From here the database only accepts the new passwords: update .env before anything else.
tmp=$(mktemp .env.rotate.XXXXXX)
trap 'rm -f "$tmp"' EXIT
sed \
  -e "s/^ARGUS_DB_PASSWORD=.*/ARGUS_DB_PASSWORD=$ARGUS_NEW_DB_PASSWORD/" \
  -e "s/^ARGUS_MIGRATION_PASSWORD=.*/ARGUS_MIGRATION_PASSWORD=$ARGUS_NEW_MIGRATION_PASSWORD/" \
  .env > "$tmp"
mv "$tmp" .env
trap - EXIT

$compose up -d --wait
echo "rotate: database passwords rotated and services recreated"
