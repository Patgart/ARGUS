#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Restore an ARGUS backup made by scripts/backup.sh (ARGUS-027). This REPLACES the current
# database. Application services are stopped during the restore and started afterwards.
#
# Usage: scripts/restore.sh <backup-directory> --replace-current-data
# Set ARGUS_COMPOSE to select overlays, as for scripts/backup.sh.
set -eu
cd "$(dirname "$0")/.."
compose=${ARGUS_COMPOSE:-docker compose}
apps="argus-backend argus-worker argus-scheduler"

source_dir=${1:-}
shift || true
confirm=no
for argument in "$@"; do
  case "$argument" in
    --replace-current-data) confirm=yes ;;
    *) echo "restore: unknown option $argument" >&2; exit 64 ;;
  esac
done
if [ -z "$source_dir" ] || [ "$confirm" != yes ]; then
  echo "usage: scripts/restore.sh <backup-directory> --replace-current-data" >&2
  exit 64
fi

(cd "$source_dir" && sha256sum -c --quiet SHA256SUMS) || { echo "restore: checksum mismatch" >&2; exit 1; }
grep -qx 'format=argus-backup-1' "$source_dir/manifest" || { echo "restore: unknown format" >&2; exit 1; }
expected=$(sed -n 's/^alembic_head=//p' "$source_dir/manifest")

db() { $compose exec -T argus-db "$@"; }
db pg_restore --list < "$source_dir/argus.dump" > /dev/null

trap 'echo "restore: failed; application services stay stopped until a restore succeeds" >&2' EXIT
echo "restore: stopping $apps"
# shellcheck disable=SC2086
$compose stop $apps
db psql -U postgres -d postgres -v ON_ERROR_STOP=1 -q -c 'DROP DATABASE IF EXISTS argus WITH (FORCE)'
db pg_restore -U postgres -d postgres --create --exit-on-error < "$source_dir/argus.dump"
head=$(db psql -U postgres -d argus -tAX -v ON_ERROR_STOP=1 -c 'SELECT version_num FROM alembic_version')
if [ "$head" != "$expected" ]; then
  echo "restore: schema $head does not match the backup manifest ($expected)" >&2
  exit 1
fi

echo "restore: starting $apps"
# The migrate job runs first through the dependencies and is a no-op at the restored head.
# shellcheck disable=SC2086
$compose up -d --wait $apps
trap - EXIT
echo "restore: restored schema $head from $source_dir"
