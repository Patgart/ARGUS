#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Exercise rejection paths without any Docker dependency or live database.
set -eu
repo=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
mkdir -p "$scratch/scripts" "$scratch/fixture"
cp "$repo/scripts/restore.sh" "$repo/scripts/rotate-db-passwords.sh" "$scratch/scripts/"
cd "$scratch"

cat > compose-stub <<'SH'
#!/bin/sh
echo "unexpected Compose call" >&2
touch compose-called
exit 2
SH
chmod +x compose-stub
export ARGUS_COMPOSE=./compose-stub

must_reject() {
  expected=$1
  shift
  if "$@" > output 2>&1 || [ -e compose-called ]; then
    echo "expected rejection before contacting Compose" >&2
    exit 1
  fi
  grep -F "$expected" output >/dev/null
}

echo 'synthetic archive' > fixture/argus.dump
printf 'format=argus-backup-1\nalembic_head=0005_finding_decided_at\n' > fixture/manifest
(cd fixture && sha256sum manifest > SHA256SUMS)
must_reject 'incomplete checksum list' sh scripts/restore.sh fixture --replace-current-data

for mode in --binary --text; do
  (cd fixture && sha256sum "$mode" argus.dump manifest > SHA256SUMS)
  if sh scripts/restore.sh fixture --replace-current-data > output 2>&1; then
    echo "expected the Compose stub to stop the restore" >&2
    exit 1
  fi
  test -e compose-called
  rm -- compose-called
done

printf 'ARGUS_DB_PASSWORD=fixture\n' > .env
must_reject 'exactly one ARGUS_MIGRATION_PASSWORD' sh scripts/rotate-db-passwords.sh
printf 'ARGUS_MIGRATION_PASSWORD=fixture\nARGUS_DB_PASSWORD=duplicate\n' >> .env
must_reject 'exactly one ARGUS_DB_PASSWORD' sh scripts/rotate-db-passwords.sh
