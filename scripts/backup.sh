#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Back up ARGUS state (ARGUS-027): the PostgreSQL database, which is authoritative. The
# broker and Redis hold no state that needs a backup: Celery re-declares its queues, the
# broker account comes from the environment (and from boot-time definitions under DEC-0004),
# queued messages are re-triggered from durable job state, and Redis holds only caches.
#
# Usage: scripts/backup.sh [target-directory]
# Set ARGUS_COMPOSE to select overlays, e.g. "docker compose -f compose.yml -f compose.prod.yml".
set -eu
cd "$(dirname "$0")/.."
compose=${ARGUS_COMPOSE:-docker compose}
target=${1:-backups/$(date -u +%Y%m%dT%H%M%SZ)}
umask 077

mkdir -p -- "$(dirname -- "$target")"
mkdir -- "$target" || { echo "backup: cannot create $target; refusing to overwrite" >&2; exit 1; }
trap 'echo "backup: failed; removing incomplete $target" >&2; rm -rf -- "$target"' EXIT

db() { $compose exec -T argus-db "$@"; }

head=$(db psql -U postgres -d argus -tAX -v ON_ERROR_STOP=1 -c 'SELECT version_num FROM alembic_version')
db pg_dump -U postgres -d argus --format=custom --create > "$target/argus.dump"
# Prove the archive is complete and readable before calling the backup good.
db pg_restore --exit-on-error --file=/dev/null < "$target/argus.dump"

{
  echo "created_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "alembic_head=$head"
  echo "format=argus-backup-1"
} > "$target/manifest"
(cd "$target" && sha256sum argus.dump manifest > SHA256SUMS)

trap - EXIT
echo "backup: wrote $target (schema $head)"
