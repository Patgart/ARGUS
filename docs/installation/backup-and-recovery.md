# Backup, recovery and credential rotation

ARGUS keeps its authoritative state in PostgreSQL. The other services can be rebuilt:

- **Broker:** Celery declares its queues again. The broker account comes from `.env`. Messages still queued at the time of a failure are lost; with the job contract (ADR 0005) their durable job state lives in PostgreSQL and they are triggered again.
- **Redis:** holds only caches and the scheduler heartbeat.
- **Prometheus:** metrics are operational history. Snapshot the `metrics` volume separately if you need them.

The scripts below use `docker compose` in the repository root. To use other overlays, set `ARGUS_COMPOSE`, for example `ARGUS_COMPOSE="docker compose -f compose.yml -f compose.prod.yml"`.

## Back up

```sh
scripts/backup.sh                # writes backups/<UTC timestamp>/
scripts/backup.sh /secure/path   # or a directory of your choice; it must not exist yet
```

A backup directory contains:

- `argus.dump`: a PostgreSQL custom-format archive with `--create`. It includes the schema, data, the `vector` extension and the table grants of the runtime and migration roles.
- `manifest`: the Alembic revision and the creation time.
- `SHA256SUMS`.

The script checks that the archive can be read before it reports success, and it removes an incomplete directory on failure. Files are created with mode 0600. The archive contains all ARGUS data, so store it encrypted and with the same access controls as the database.

Database roles are not in the archive: the database image creates them on first start (`deployment/postgres/bootstrap.sql`), and their passwords come from `.env`.

## Restore

```sh
scripts/restore.sh backups/<timestamp> --replace-current-data
```

The script:

1. Verifies the checksums and the archive before it changes anything.
2. Stops the API, worker and scheduler.
3. Drops the `argus` database and restores it from the archive.
4. Checks that the restored Alembic revision matches the manifest.
5. Starts the services again. The migration job upgrades an older backup to the current code.

If any step fails, the application services stay stopped and the script says so. Fix the cause and run it again.

**Disaster recovery on a new host or after losing volumes:** restore the repository and `.env`, run `docker compose up -d --wait` so that the database is bootstrapped with the roles, then run the restore.

## Rotate database passwords

```sh
scripts/rotate-db-passwords.sh
```

This generates new passwords for the runtime role (`argus`) and the migration role (`argus_migrator`) and applies them in PostgreSQL. It then writes them to `.env` (mode 0600) and recreates the services. The passwords never appear on a command line. Connections with the old passwords are refused from then on. The administrator password (`ARGUS_DB_ADMIN_PASSWORD`) only applies when a database volume is first created.

## Rotate the broker password

Generate a new value for `ARGUS_BROKER_PASSWORD` in `.env`, then change it on the broker and restart the applications:

```sh
docker compose exec argus-broker rabbitmqctl change_password argus   # prompts for the new password
docker compose up -d --wait
```

With the boot-time broker account proposed in DEC-0004, recreating the broker and the applications is enough.

## Verified behaviour

These checks ran with synthetic data on 2026-12-07 (ARGUS-027).

| Check | Result |
| --- | --- |
| In-place restore after the data was deleted | The data returned, the Alembic revision matched, and readiness reported `ok`. The runtime role could still insert, could not delete append-only evidence and could not create tables |
| Restore onto new database and broker volumes | Same result. The Celery round trip passed |
| Restore without `--replace-current-data` | Refused with a usage message; nothing changed |
| Restore from a modified archive | Refused on the checksum before any change |
| Database password rotation | The old runtime password was refused over the network and the new one accepted. Readiness `ok`, and `.env` stayed at mode 0600 |
| Broker password rotation | Not yet exercised with the current broker. Verified for the DEC-0004 revision 3 broker (new password accepted, old refused) |
