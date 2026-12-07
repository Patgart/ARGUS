# Backup, recovery and credential rotation

ARGUS keeps its authoritative state in PostgreSQL. The other services can be rebuilt:

- **Broker:** Celery declares its queues again, and the broker image recreates its single application account from `.env` on every start. Queued messages are not in the backup. See [Broker state](#broker-state) before a restore or a rebuild.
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
3. Renames the active database to `argus_before_restore`, then restores the archive into `argus`.
4. Checks that the restored Alembic revision matches the manifest.
5. Starts the services and waits for readiness. The migration job upgrades an older backup to the current code. Once the services are ready, the script removes the retained database.

If restore fails after the rename, the previous database is available as `argus_before_restore`. The script refuses another restore while it exists. To recover the previous database, stop application services, remove the failed replacement if present, rename `argus_before_restore` to `argus`, and restart the previous compatible application revision. Keep both copies until you have identified which database to recover. Plan space for the retained database and the restored archive during the procedure.

**Disaster recovery on a new host or after losing volumes:** restore the repository and `.env`, then run `docker compose up -d --wait argus-db` with the selected overlays to bootstrap the database roles. Run the restore before starting the rest of the stack.

## Rotate database passwords

```sh
scripts/rotate-db-passwords.sh
```

Run rotation from a checkout whose root `.env` supplies both database role passwords, each on one assignment line. The script prepares the replacement file with restricted permissions, applies both role changes in one PostgreSQL transaction, then installs the file and recreates the services. Passwords travel through the process environment and PostgreSQL input, with no plaintext in command arguments. If PostgreSQL or file replacement fails, the script retains the prepared `.env.rotate.*` file. Verify against the database which credentials work before promoting that file or trying the rotation again. Protect it like `.env`. If service recreation fails after the file replacement, retry Compose with the updated `.env`. The administrator password (`ARGUS_DB_ADMIN_PASSWORD`) only applies when a database volume is first created.

## Broker state

The database archive does not contain broker messages. Phase 0 makes no recovery guarantee for queued work: durable job state in PostgreSQL arrives with the job contract (ADR 0005), which is not part of this release. Drain the broker before a restore or a rebuild:

1. Stop the scheduler so that nothing new is queued: `docker compose stop argus-scheduler`.
2. Wait until every queue in the `argus` virtual host shows `0` in both columns:

    ```sh
    docker compose exec argus-broker rabbitmqctl -q list_queues -p argus name messages messages_unacknowledged
    ```

3. Run the restore. It starts the scheduler again.

What happens to messages that are still queued:

- **In-place restore:** the broker volume is kept, so the messages survive and the worker processes them against the restored database. This is why you drain first.
- **New host or new broker volume:** the messages are lost. Trigger the affected work again after the restore.

## Rotate the broker password

Generate a new value for `ARGUS_BROKER_PASSWORD` in `.env`, then recreate the broker and the applications:

```sh
docker compose up -d --wait
```

On every start, the broker resets the application account from `.env` before it accepts application connections, so the old password stops working.

## Verified behaviour

These checks ran with synthetic data on 2026-12-07 (ARGUS-027), last on the combined candidate with the broker account change (DEC-0004 revision 3) and the recovery safety change.

| Check | Result |
| --- | --- |
| In-place restore after the data was deleted | The data returned, the Alembic revision matched, and readiness reported `ok`. The runtime role could still insert, could not delete append-only evidence and could not create tables |
| Restore onto new database and broker volumes | Same result. The Celery round trip passed |
| Interrupted restore (a manifest that does not match the archive) | Stopped after the rename. `argus_before_restore` kept the data written after the backup, a second restore was refused, and the documented rename brought the previous database back. The full restore then passed and removed the retained database |
| Restore without `--replace-current-data` | Refused with a usage message; nothing changed |
| Restore from a modified archive | Refused on the checksum before any change |
| Database password rotation | The old runtime and migration passwords were refused over the network and the new ones accepted. Readiness `ok`, and `.env` stayed at mode 0600 |
| Broker password rotation | The old password was refused, the new one accepted, and the Celery round trip passed |
| Broker state across a restore | A durable synthetic message survived an in-place restore and was lost with a new broker volume, as described above. The account came back from `.env` on the new volume |
