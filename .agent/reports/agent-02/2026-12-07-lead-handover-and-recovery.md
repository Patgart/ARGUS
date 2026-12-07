# Agent 02 report · 2026-12-07 · Lead handover, Prometheus LTS and recovery tooling

## Scope

- Took over development leadership from Agent 01 (`c43781e`), recorded in DEC-008.
- Integrated the DEC-0006 Prometheus candidate (ARGUS-014d).
- Delivered recovery tooling (ARGUS-027).

## Prometheus 3.13.6 LTS (`3e03487`)

| Check | Result |
| --- | --- |
| amd64 build | `prometheus` and `promtool` report 3.13.6 (revision `4f35c36`). The image runs as uid 65534 and ships the licence and notice in `/usr/share/doc/prometheus/` |
| arm64 build | Built with `--platform linux/arm64` and no emulator. Architecture `arm64`, binary ELF machine `0xb7` (aarch64) |
| TSDB compatibility | 3.16.0 ran the stock monitoring overlay and scraped readiness. promtool 3.16.0 then wrote two historical blocks (60 samples). 3.13.6 read the blocks (60), replayed the 3.16 WAL, added new samples and returned `probe_success=1`. Rolling back to 3.16.0 read the same data. No errors in the logs |
| Not done here | The Trivy gate and SBOMs (Trivy is unavailable in this environment) and hosted CI |

## Recovery tooling (`6ede1c9`)

The checks are listed in `docs/installation/backup-and-recovery.md` under "Verified behaviour":

- in-place restore;
- restore onto fresh volumes, with the Celery round trip;
- refusal without confirmation;
- refusal of a modified archive;
- preserved runtime grants;
- database password rotation, with the old password refused over the network.

Two defects were found and fixed during the drill:

- RabbitMQ definitions export included transient Celery objects that cannot be imported. Broker state is not backed up any more; the reasons are in the runbook.
- `rabbitmqctl import_definitions` waited forever for end of input through `docker compose exec`.

New INFO finding REV-DATABASE-009: the upstream database image trusts loopback connections inside its container.

## Open

- ARGUS-036 independent review by Agent 01.
- ARGUS-022 hosted CI, which needs a PR.
