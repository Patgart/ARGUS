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
