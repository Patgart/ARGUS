# ADR 0004 · Core data model, provenance and finding lifecycle

Status: accepted as the Phase 1 baseline by the maintainer on 2026-12-08 through migration `0005_finding_decided_at`. [Maintainer sign-off in DEC-0001](../../governance/decisions/DEC-0001-core-model.md#maintainer-sign-off-2026-12-08). The core model was introduced in migration `0003_core_model` and `argus.domain`. Addresses REV-ARCHITECTURE-001.

## Context

Every ARGUS capability (connectors, scanners, intelligence, exposure analysis, reporting, Cortex) produces or consumes assets and findings. The most damaging defects in exposure management platforms are data-integrity defects: assets merged because they shared an IP address, duplicate findings per source, findings closed because a scan failed, and history that cannot be interpreted after definitions change. These must be prevented by the model, not by connector discipline.

## Decision

### Provenance

- `source_instance`: one configured integration or scanner instance. Multiple instances of the same provider are distinct.
- `collection_run`: one collection by a source instance, with `status` (`running`, `succeeded`, `failed`, `cancelled`), `completeness` (`complete`, `partial`, `unknown`) and the declared `scope`. The database refuses `complete` unless the run succeeded.
- `observation`: an append-only, normalised record from a run, with the source record ID, observation time, payload and payload hash. Re-ingesting the same payload in a run is idempotent.

### Assets and identity

- `asset` is ARGUS's own identity. `asset_identifier` attaches typed identifiers with a namespace.
- **Strong** identifiers (`source_record` scoped by source instance, `serial_number` scoped by vendor, `hardware_uuid`, `cloud_instance` scoped by account) may link observations to an existing asset. A strong identifier belongs to at most one asset (partial unique index).
- **Weak** identifiers (`ip`, `mac`, `fqdn`, `hostname`) are attributes. They never merge assets on their own, because DHCP, NAT, overlapping ranges, virtual MACs, cluster VIPs and renamed hosts make them ambiguous. IP addresses always carry a routing-domain namespace (VRF or network zone).
- When strong identifiers point to more than one asset the correlation returns a conflict and nothing is merged automatically (`argus.domain.identity.correlate`).

### Vulnerabilities, findings and evidence

- `vulnerability` is the definition (scheme and identifier, e.g. `CVE`/`CVE-2026-0001`). It holds no asset state.
- `finding` is one vulnerability on one asset component instance, unique on `(asset_id, vulnerability_id, component_key)`. Several sources reporting the same vulnerability update one finding.
- `finding_evidence` is append-only and records every `present`, `absent` or `inconclusive` fact with its run and optional observation. The runtime role can insert and read evidence, events and observations but cannot update or delete them; no table grants `DELETE`.
- `finding_event` is the append-only, totally ordered (`seq`) history of status changes with actor kind (`user`, `system`, `ai`) and reason.

### Status and confidence

The brief's states mix two dimensions, so the model separates them:

- `status` (workflow): `open`, `pending_verification`, `resolved`, `mitigated`, `risk_accepted`, `false_positive`, `not_applicable`.
- `confidence` (detection): `confirmed`, `suspected`, `unknown`.

### Lifecycle rules (`argus.domain.lifecycle`)

1. Absence resolves an `open` or `pending_verification` finding only if the run succeeded, was complete, covered the asset and the source can detect that vulnerability. Otherwise the absence is stored as `inconclusive` evidence and nothing changes.
2. Detection after resolution reopens. Detection during `pending_verification` reopens.
3. Human decisions (`mitigated`, `risk_accepted`, `false_positive`, `not_applicable`) are never overwritten by automated evidence; evidence is still recorded.
4. Confidence never decreases because a weaker source reports the same finding.
5. Only `user` actors change status manually. `ai` and `system` actors cannot. Nobody sets `resolved` manually; a user requests verification and conclusive evidence resolves it. `risk_accepted`, `false_positive` and `not_applicable` require a justification.
6. Run status and completeness are read from the database during absence processing, not trusted from the caller.
7. Preserve late observations as evidence. An absence must be strictly newer than the latest detection and workflow change to resolve a finding. Reopening a resolved finding requires a detection at or after the latest conclusive absence and resolution time. At equal evidence timestamps, a detection takes precedence. Verification results must follow a request for verification: the collection run must start after the latest manual decision, and both times come from the database clock (`collection_run.started_at` and `finding.decided_at`, migration `0005_finding_decided_at`). Source clocks can be skewed, so source timestamps order evidence only against other evidence. The finding's first and last detection timestamps describe the observed data even when it arrived out of order.

## Consequences

- Connectors must report run completeness and scope honestly; the connector SDK contract will require it (ARGUS-026).
- ARGUS-020 provides the asset identity rules and tests. ARGUS-004 covers transactional application of those rules during asset and observation ingestion, including source/run/asset provenance validation before a finding can link to an observation.
- The isolated ARGUS-004 fixture implementation uses a versioned, canonical JSON payload for replay within a run. Replays return the original asset and observation, including after the run ends. Strong identity keys serialize matching across sources. A conflicting match returns the candidate asset IDs before any write. The record's source identity is derived from its collection, and a finding that links to an observation must use its run, asset and observation time.
- New runs use `clock_timestamp()`. Inventory observations and finding evidence require timezone-aware source times no more than five minutes ahead of the database clock. The five-minute tolerance accommodates modest skew while bounding the evidence watermark. Later timestamps are rejected before writes. The fixture service preserves historical observations and performs no connector or job orchestration.
- Correlation is conservative: some duplicates will exist until a strong identifier links them. This is preferred over silent wrong merges and will be surfaced as a review queue.
- Not yet modelled, deliberately deferred: component inventory (software and firmware), risk scores, exposure, expiry of evidence by age, retention policy and identifier history beyond `first_seen`/`last_seen`. These extend the model without changing the rules above.
- Historical integrity: evidence references runs and observations, and vulnerability definitions are separate rows, so past findings stay interpretable when definitions or assets change. Versioned vulnerability definitions are still to be designed with ARGUS-006.

- The current state of a source record (ARGUS-005, REV-DATABASE-007) is its observation with the latest `observed_at`, then the latest `recorded_at`, then the greatest ID. The last rule is arbitrary but stable. Observations remain append-only history (`argus.domain.inventory_view`).

## Alternatives considered

- IP-and-hostname heuristics for asset merging: rejected as unsafe across NAT, DHCP and VRFs.
- One finding per source: rejected because it duplicates work and hides corroboration.
- PostgreSQL enum types for states: rejected in favour of check constraints, which are simpler to evolve in migrations.
