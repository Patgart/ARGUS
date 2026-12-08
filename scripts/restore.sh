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

(
  cd "$source_dir" &&
  # Require checksums for both specific files. Checking an arbitrary checksum list can
  # succeed even when neither the archive nor the manifest was verified.
  [ "$(wc -l < SHA256SUMS)" -eq 2 ] &&
  grep -Eq '^[0-9a-f]{64} [ *]argus\.dump$' SHA256SUMS &&
  grep -Eq '^[0-9a-f]{64} [ *]manifest$' SHA256SUMS &&
  sha256sum -c --quiet SHA256SUMS
) || { echo "restore: checksum mismatch or incomplete checksum list" >&2; exit 1; }
grep -qx 'format=argus-backup-1' "$source_dir/manifest" || { echo "restore: unknown format" >&2; exit 1; }
expected=$(sed -n 's/^alembic_head=//p' "$source_dir/manifest")
[ -n "$expected" ] || { echo "restore: missing schema revision" >&2; exit 1; }

db() { $compose exec -T argus-db "$@"; }
db pg_restore --exit-on-error --file=/dev/null < "$source_dir/argus.dump"
retained=$(db psql -U postgres -d postgres -v ON_ERROR_STOP=1 -tAX \
  -c "SELECT 1 FROM pg_database WHERE datname = 'argus_before_restore'")
if [ -n "$retained" ]; then
  echo "restore: resolve the previous argus_before_restore database before retrying" >&2
  exit 1
fi

trap 'echo "restore: failed; inspect service state and the retained argus_before_restore database" >&2' EXIT
echo "restore: stopping $apps"
# shellcheck disable=SC2086
$compose stop $apps
db psql -U postgres -d postgres -v ON_ERROR_STOP=1 -q \
  -c 'ALTER DATABASE argus RENAME TO argus_before_restore'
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
$compose exec -T argus-backend python -m argus.probe ready
trap - EXIT
if ! db psql -U postgres -d postgres -v ON_ERROR_STOP=1 -q \
  -c 'DROP DATABASE argus_before_restore'; then
  echo "restore: the restored database is ready; clean up argus_before_restore manually" >&2
fi
echo "restore: restored schema $head from $source_dir"
