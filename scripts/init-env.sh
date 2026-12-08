#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
set -eu
cd "$(dirname "$0")/.."
umask 077
set -C
db_admin=$(openssl rand -hex 32)
db=$(openssl rand -hex 32)
migration=$(openssl rand -hex 32)
broker=$(openssl rand -hex 32)
sed \
  -e "s/^ARGUS_DB_ADMIN_PASSWORD=$/ARGUS_DB_ADMIN_PASSWORD=$db_admin/" \
  -e "s/^ARGUS_DB_PASSWORD=$/ARGUS_DB_PASSWORD=$db/" \
  -e "s/^ARGUS_MIGRATION_PASSWORD=$/ARGUS_MIGRATION_PASSWORD=$migration/" \
  -e "s/^ARGUS_BROKER_PASSWORD=$/ARGUS_BROKER_PASSWORD=$broker/" \
  .env.example > .env
printf '%s\n' 'Created .env with generated development passwords.'
