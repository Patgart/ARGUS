# Roadmap

| Phase | Deliverables |
| --- | --- |
| 0 · Project Foundation | Repository conventions, Compose development, FastAPI, React, migration, jobs, CI and security baseline |
| 1 · Asset Intelligence | Unified assets, connector SDK, NetBox, CrowdStrike, asset correlation, inventory views |
| 2 · Vulnerability Intelligence | CVE and NVD, CISA KEV, EPSS, OSV and advisories, version matching, passive detection |
| 3 · Active Scanning | Scanner SDK, distributed node boundaries, policy enforcement, network discovery, scanner and authenticated assessment integration, normalised evidence |
| 4 · Security Infrastructure Integration | Check Point, FortiGate, NetScaler, Kemp, policy snapshots and firmware inventory. Extend to Active Directory, Entra ID and VMware vCenter through the connector SDK |
| 5 · Exposure Management | Topology, firewall policy, routing, NAT, published services, reachability and path visualisation |
| 6 · Security and Compliance Assessment | Declarative rules, configuration auditing, internal standards, drift, compliance reports |
| 7 · ARGUS Cortex | Provider SDK, Ollama and OpenAI-compatible providers, discovery, governance, explanations, advisory processing, prompts and workflow routing |
| 8 · ARGUS Copilot | Permission-aware knowledge, RAG, BookStack, read-only tools, evidence-grounded answers and evaluation |
| 9 · Remediation and Enterprise Operations | Workflows, SLAs, ticketing, risk acceptance, verification, reports, hardening and performance |

Phase 3 candidate integrations include Nmap, OpenVAS, Nuclei, TLS engines, authenticated SSH and Windows assessments, SNMPv3 discovery and container vulnerability assessment. Any bundled engine or content requires a redistribution review first. See [Third-party notices](THIRD_PARTY_NOTICES.md).

The selected later-phase stack includes ECharts for reporting, Cytoscape.js and NetworkX for topology, HTTPX for provider I/O, OpenBao for secrets, S3-compatible object storage, OpenTelemetry for signals, and Prometheus and Grafana for monitoring.

## Phase exit evidence

| Phase | Evidence required |
| --- | --- |
| 0 | Exact-candidate CI and image gate with SBOMs, staging OIDC and TLS, verified migrations and recovery, and a recorded release decision. |
| 1 | Repeatable synthetic read-only connector ingestion through role-protected inventory views. Verify identity conflicts, run completeness, provenance and replay. |
| 2 | Normalised intelligence and reproducible matching against fixture component versions with source attribution. |
| 3 | Synthetic evidence integrates with the findings workflow and honours documented scope and authorization boundaries. |
| 4 | Read-only fixture inventories and policy snapshots preserve source data and report collection completeness. |
| 5 | Mock topologies yield reproducible reachability decisions with source evidence and explicit unknowns. |
| 6 | Versioned fixture rules produce repeatable drift and compliance evidence. |
| 7 | Optional provider tests demonstrate enforced data policy and explicit routing, including operation with AI disabled. |
| 8 | Permission-filtered retrieval cites evidence and denies access outside the caller's authorisation. |
| 9 | An audited remediation scenario verifies closure, SLA state, reporting and recovery procedures. |

Phase 0 release evidence and the first synthetic inventory workflow are the immediate priorities. The [governance baseline](docs/governance/initial-product-assessment.md) records current maturity and release prerequisites.
