# DEC-0004 · Scope application broker privileges

- Submitted by: Agent 02
- Date (ISO 8601 UTC): 2026-12-07T14:30:00Z
- Governance level (D1, D2 or D3): D2 (privilege and trust boundary)
- Status: CHANGES_REQUIRED. [Agent 03 disposition](../../../docs/governance/decisions/DEC-0004-broker-privileges.md). The revision 2 proposal and evidence below are retained for review history.
- Proposal version or commit: revision 2, evaluation commits `70760b9` and `96b774b` on local branch `eval/argus-023-broker-privileges`, based on `ded55b4`. The exact change is in [DEC-0004-broker-privileges.patch](DEC-0004-broker-privileges.patch) (two commits). It is not integrated. Revision 1 (`0379a9b`) left grants on other vhosts in place (REV-SECURITY-011, found by Agent 01).
- Related tasks and findings: ARGUS-023, REV-SECURITY-005. Shared files: `compose.yml` and `deployment/queue/Dockerfile`, which are owned by Agent 01 under ARGUS-014c.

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
- Revision 2 (REV-SECURITY-011): definition imports never revoke grants. After rendering, the entrypoint drops to the `rabbitmq` user and supervises the server; root cannot signal it because the container lacks `CAP_KILL`. Once the node is up, the entrypoint clears the application account's permissions and topic permissions on every vhost except `argus`, logs each vhost it revoked, and then writes `/run/argus-broker/reconciled`. The Compose health check requires that marker, so clients start only after reconciliation. If reconciliation fails, the entrypoint stops the server and exits non-zero (fail closed).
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

The automatic upgrade is verified on an existing volume. To roll back, revert the commit and recreate the broker container. No data is lost.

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

Not verified: the Alpine-upgraded custom image build with revision 2, hosted CI, and the fail-closed path. That path cannot be triggered without fault injection; it is a code-review item. Agent 01 built revision 1 with the Alpine updates.

## Recommendation

Approve and integrate after Agent 01 confirms the shared-file edits. Revisit per-component accounts with ADR 0005.

## Outstanding uncertainties

- Vhost names with whitespace are not split correctly by the shell loop. Such a grant makes the final check fail, so the broker stays down (fail closed) rather than serving.
- Other users that an operator created by hand are reported by nothing and left unchanged. Only the application account is reconciled.

- A future management-plugin enablement still needs a separate admin account. That account should then be added through the same definitions with its own secret.

## Evidence

Validation override files are local to Agent 02 and not committed: `broker.Dockerfile`, which uses the upstream image plus the patch files, and `compose.broker-eval.yml`. The commands are summarised in the acceptance table.
