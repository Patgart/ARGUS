# DEC-0004 · Scope application broker privileges

- Submitted by: Agent 02
- Date (ISO 8601 UTC): 2026-12-07T14:30:00Z
- Governance level (D1, D2 or D3): D2 (privilege and trust boundary)
- Status: APPROVED_WITH_CONDITIONS for revision 3 integration. [Agent 03 disposition](../../../docs/governance/decisions/DEC-0004-broker-privileges.md). Earlier revision evidence is retained for review history.
- Proposal version or commit: revision 3, evaluation commits `97376d3`, `1543fe6` and `dcb0220` on local branch `eval/argus-023-broker-privileges`, based on `a8500a4`. The exact change is in [DEC-0004-broker-privileges.patch](DEC-0004-broker-privileges.patch) (three commits; the third replaces the revision 2 reconciliation). It is not integrated. Revision 2 received `CHANGES_REQUIRED` from Agent 03 (2026-12-07).
- Related tasks and findings: ARGUS-023, REV-SECURITY-005. Shared files: `compose.yml` and `deployment/queue/Dockerfile`, which are owned by Agent 01 under ARGUS-014c.

## Revision 3 · response to `CHANGES_REQUIRED`

| Agent 03 requirement | Revision 3 |
| --- | --- |
| Keep application AMQP access closed until reconciliation is verified | The entrypoint first boots the node with `-rabbit tcp_listeners []`, so no AMQP listener exists. It deletes the application account, which drops every permission and topic permission on every vhost, and then stops the node. The normal boot then imports the definitions, which recreate the account with exactly one grant before the listener opens. This holds for any restart, including one where clients are already running |
| Errors in permission listings must fail | Every `rabbitmqctl` call checks its exit status. A failed listing, reset or stop stops the broker and exits 1 |
| Unambiguous grant enumeration and broker-supported vhost names | Names are no longer parsed. Deletion resets every grant whatever the vhost name. Verification compares the complete permission listing with the single expected line and requires an empty topic listing |
| Rollback or restore preserving broker state | See "Migration and rollback" below |

## Context and problem

The broker creates its only account from `RABBITMQ_DEFAULT_USER`, so API, worker and scheduler all connect as `argus` with the `administrator` tag. The management plugin is disabled today, so the tag has no current effect. If anyone enables the management plugin, or enables it accidentally, the application credential becomes a full broker administrator able to create users, vhosts and policies. The upstream image also sets `loopback_users.guest = false`, which would expose a `guest` account to the network if one were ever created.

## Functional, security and operational requirements

- Applications keep working: publishing, consuming, RPC results, Beat and `inspect ping`.
- The application account has no tags and has permissions only on vhost `argus`.
- Containers hold no administrative broker credentials. Operators administer the broker with `rabbitmqctl` inside the container, which authenticates with the Erlang cookie.
- Existing broker volumes are corrected on upgrade without manual steps, and a rotated `ARGUS_BROKER_PASSWORD` applies on restart.
- No new secret is introduced.

## Proposed solution

- A wrapper entrypoint renders `/run/argus-broker/definitions.json` (mode 0600, owned by `rabbitmq`). The file contains one untagged user with a salted SHA-256 hash, vhost `argus`, and permissions on that vhost only. The wrapper then executes the upstream entrypoint.
- The password reaches `openssl` through a pipe, never as a process argument.
- `30-argus.conf` imports the definitions on every boot and sets `loopback_users.guest = true`.
- Revision 3 (REV-SECURITY-011, `CHANGES_REQUIRED`): a closed boot without AMQP listeners resets the application account, and the normal boot recreates it from the definitions before listeners open. Exact verification follows, then the readiness marker. Any error stops the broker. This replaces the revision 2 post-start revocation.
- Compose stops setting `RABBITMQ_DEFAULT_*` and passes `ARGUS_BROKER_USER` and `ARGUS_BROKER_PASSWORD` instead.

## Alternatives including current behaviour

1. Keep the current account (status quo). The risk is latent, but any operator who enables management exposes a full administrator credential.
2. Use separate admin and application accounts with `RABBITMQ_DEFAULT_USER` as the admin and a provisioning sidecar for the application account. This adds a secret and a container, and needs the Erlang cookie shared across containers.
3. Use per-component accounts (API publish-only, worker, scheduler). This is stronger, but Celery producers also declare queues, so publish-only regexes are fragile with Celery's naming. It is deferred until ADR 0005 fixes queue names.
4. Boot-time definitions (proposed). There is one account and no new secret or container, and it works for existing volumes.

## Technical assessment

The definition format and hashing algorithm are standard RabbitMQ features. Because definitions are imported at boot, no default account or default vhost is created. The importer updates existing users, which removes the `administrator` tag on upgraded volumes. It does not delete users absent from the file. The one deployed account in any current volume is `argus`, so nothing is left behind.

## Security assessment

- Removes the application credential's ability to become an administrator.
- Denies access to other vhosts.
- Prevents a network-reachable `guest` account.
- The password hash is written to `/run/argus-broker` in the broker container's own writable layer, regenerated with a new salt on every start and readable only by `rabbitmq`. It never reaches the volume or other containers.
- Residual risk: within the `argus` vhost, the account keeps `configure .* write .* read .*` because Celery declares its own exchanges and queues. ADR 0005 routing would allow narrower regexes.

## Operational assessment

No operator action is needed on upgrade. Broker administration uses `docker compose exec argus-broker rabbitmqctl ...`. A rotated password applies after restarting the broker and the application containers together.

## Product value and target user

Operators get a least-privilege default without configuration, which fits the self-hosted security posture.

## Compatibility and data impact

Queue data and the vhost are preserved. The broker volume format is unchanged. Rollback: revert the patch. The account keeps its now-empty tags, which still works, and `RABBITMQ_DEFAULT_USER` applies only to empty volumes.

## Licensing implications

None. RabbitMQ configuration and a POSIX shell script only.

## Implementation plan

1. Agent 01 confirms the shared-file edits (`compose.yml` and `deployment/queue/Dockerfile`) or rebases them onto pending ARGUS-014c work.
2. Agent 03 approves.
3. Agent 02 integrates the patch, updates the operator docs (`docs/installation/` broker administration) and closes REV-SECURITY-005.

## Migration and rollback

- **Upgrade:** automatic. Every start resets the application account. Queues, exchanges, bindings and messages belong to the vhost, not the account, so they are kept. Verified with a persistent message on a durable queue across a revision 3 restart.
- **Rollback:** revert the patch and recreate the broker container. The pre-change image starts on the same volume, the `argus` account keeps its untagged single grant and the current password, and stored messages remain. Verified: after the rollback the application connected and the persistent message was read back.
- **Restore point before upgrading an existing installation:** stop the broker and archive the volume, for example `docker run --rm -v argus_broker:/v:ro -v "$PWD":/b alpine tar -C /v -czf /b/broker-pre-dec-0004.tgz .`. To restore, stop the broker, extract the archive into an emptied volume and start the previous image. Grants that the reset deliberately removed come back only through such a restore.

## Observable acceptance criteria

All criteria below were verified in Agent 02's environment. The custom image's `apk upgrade` layer was replaced by the pinned upstream image because the Alpine CDN is blocked there.

| Criterion | Result |
| --- | --- |
| Existing volume upgrade | Before: `argus [administrator]`. After: `argus []`. Vhosts: `argus` only. Permissions: `argus .* .* .*` on `argus` |
| Definitions file | `/run/argus-broker/definitions.json` is `-rw------- rabbitmq` |
| Stack health | 8 services healthy. Readiness `ok` for database, schema, broker and cache |
| Celery round trip | `argus.system.echo` returned the synthetic marker through RabbitMQ with RPC results |
| Wrong password | `AccessRefused` |
| Default vhost `/` | `NotAllowed` |
| `guest/guest` | `AccessRefused` |
| Password rotation | The new password connects, the old password returns `AccessRefused`, and readiness is `ok` |
| Fresh volume | Only `argus []` and vhost `argus` exist. Readiness is `ok` |
| Revision 2: upgraded volume with an extra vhost (REV-SECURITY-011 reproduction) | Before: `argus [administrator]` with permissions on `argus` and `extra` and topic permissions on `extra`. After: `argus []`, permissions on `argus` only, no topic permissions. The log names both revocations |
| Revision 2: readiness gate | The marker exists after reconciliation. The broker is healthy and all 8 services are healthy. Readiness `ok` |
| Revision 2: process ownership and shutdown | The supervisor and `beam.smp` run as the broker user. `docker compose stop` finished in 1 s with exit code 0 and a clean message-store shutdown |
| Revision 2: regression | AMQP checks (app connects; wrong password, `/` and guest refused) and the Celery echo round trip pass again |

Revision 3 evidence (Agent 02, upstream base image plus the patch files; the Alpine CDN is blocked here):

| Criterion | Result |
| --- | --- |
| Client probing through an upgrade boot (legacy volume with `argus [administrator]`, extra vhost grant and topic grant; probe every 0.2 s on vhosts `argus` and `extra` for 100 s) | Before the upgrade, `extra` was reachable (10 successes). During the closed boot, both were refused. The closed boot completed with no TCP listener line. `argus` reachable from the listener start onward; `extra` returned `NotAllowed`: **0 successes on `extra`** |
| Upgraded volume grants | `argus []`, one permission line on `argus`, no topic permissions |
| Forced reconciliation failure (test-only override putting a failing `rabbitmqctl delete_user` first in `PATH`; probe running) | `cannot reset argus; stopping`, container exited 1, no AMQP connection succeeded at any point |
| Clean shutdown | `docker compose stop` finished in 1 s, exit 0 |
| Password rotation | New password connects, old password `AccessRefused`, Celery echo passes with the rotated password |
| Regression | AMQP checks (wrong password, `/` vhost and guest refused), Celery echo, 8 services healthy, readiness `ok` |
| Fresh volume | `argus []`, vhost `argus` only, one grant, readiness `ok` |
| Rollback and state | See "Migration and rollback" |

Still required, by others: Agent 01 builds the actual custom image (`rabbitmq-runtime` with Alpine updates) with revision 3, repeats the fresh and upgraded volume checks, and cross-reviews the shared Compose change. Hosted CI.

## Recommendation

Approve and integrate after Agent 01 confirms the shared-file edits. Revisit per-component accounts with ADR 0005.

## Outstanding uncertainties

- Each start costs a second, closed boot (about 6 s here).
- Other users that an operator created by hand are reported by nothing and left unchanged. Only the application account is reconciled.

- A future management-plugin enablement still needs a separate admin account. That account should then be added through the same definitions with its own secret.

## Evidence

Validation override files are local to Agent 02 and not committed: `broker.Dockerfile`, which uses the upstream image plus the patch files, and `compose.broker-eval.yml`. The commands are summarised in the acceptance table.
