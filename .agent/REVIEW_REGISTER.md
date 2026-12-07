# Review register

Central register of review findings. Details live in the linked reports. A finding is RESOLVED only when its acceptance criteria are verified.

| Finding | Severity | Category | Title | Status | Task | Source |
| --- | --- | --- | --- | --- | --- | --- |
| REV-DATABASE-001 | HIGH | DATABASE | Runtime role cannot access migrated objects | OPEN | ARGUS-015 | agent-02-initial-review |
| REV-ARCHITECTURE-001 | HIGH | ARCHITECTURE | Core data model undefined | OPEN | ARGUS-020 | agent-02-initial-review |
| REV-SECURITY-010 | HIGH | SECURITY | No outbound connection policy | OPEN | ARGUS-019 | agent-02-initial-review |
| REV-SECURITY-001 | MEDIUM | SECURITY | Readiness amplification | OPEN | ARGUS-016 | agent-02-initial-review |
| REV-SECURITY-002 | MEDIUM | SECURITY | Gateway headers and rate limits | OPEN | ARGUS-017 | agent-02-initial-review |
| REV-SECURITY-003 | MEDIUM | SECURITY | JWKS client behaviour | OPEN | ARGUS-018 | agent-02-initial-review |
| REV-SECURITY-005 | MEDIUM | SECURITY | Broker administrator account used by apps | OPEN | ARGUS-023 | agent-02-initial-review |
| REV-SECURITY-009 | MEDIUM | SECURITY | No audit logging | OPEN | ARGUS-024 | agent-02-initial-review |
| REV-ARCHITECTURE-002 | MEDIUM | ARCHITECTURE | Job semantics undefined | OPEN | ARGUS-025 | agent-02-initial-review |
| REV-DATABASE-002 | MEDIUM | DATABASE | No migration tests on PostgreSQL | OPEN | ARGUS-015 | agent-02-initial-review |
| REV-INFRASTRUCTURE-001 | MEDIUM | INFRASTRUCTURE | Single-stage backend image ships uv | OPEN | ARGUS-021 | agent-02-initial-review |
| REV-INFRASTRUCTURE-003 | MEDIUM | INFRASTRUCTURE | Base image vulnerabilities | OPEN | ARGUS-014 | agent-02-initial-review |
| REV-TESTING-001 | MEDIUM | TESTING | Dependency and DB behaviour untested | OPEN | ARGUS-015 | agent-02-initial-review |
| REV-DEVSECOPS-001 | MEDIUM | DEVSECOPS | CI never run; work unpublished | OPEN | ARGUS-022 | agent-02-initial-review |
| REV-LICENSING-001 | MEDIUM | LICENSING | Dual-licence contribution terms | OPEN | ARGUS-029 | agent-02-initial-review |
| REV-OPERATIONS-001 | MEDIUM | OPERATIONS | No backup/restore/rotation tooling | OPEN | ARGUS-027 | agent-02-initial-review |
| REV-INTEGRATION-001 | MEDIUM | INTEGRATION | Connector completeness and secrets | OPEN | ARGUS-026 | agent-02-initial-review |
| REV-SCANNING-001 | MEDIUM | SCANNING | Scan scope enforced only at node | OPEN | ARGUS-026 | agent-02-initial-review |
| REV-AI-001 | MEDIUM | AI | Provider locality and fallback | OPEN | ARGUS-026 | agent-02-initial-review |
| REV-SECURITY-004 | LOW | SECURITY | Token type not validated | OPEN | ARGUS-003 | agent-02-initial-review |
| REV-SECURITY-006 | LOW | SECURITY | Redis auth and eviction | OPEN | ARGUS-021 | agent-02-initial-review |
| REV-SECURITY-007 | LOW | SECURITY | Dev Vite exposure | OPEN | ARGUS-030 | agent-02-initial-review |
| REV-ARCHITECTURE-003 | LOW | ARCHITECTURE | Liveness/readiness conflated | OPEN | ARGUS-021 | agent-02-initial-review |
| REV-DATABASE-003 | LOW | DATABASE | Global statement timeout | OPEN | — | agent-02-initial-review |
| REV-INFRASTRUCTURE-002 | LOW | INFRASTRUCTURE | Production builds on host | OPEN | ARGUS-028 | agent-02-initial-review |
| REV-INFRASTRUCTURE-004 | LOW | INFRASTRUCTURE | No pids limits | OPEN | ARGUS-021 | agent-02-initial-review |
| REV-TESTING-002 | LOW | TESTING | Auth negative tests | OPEN | ARGUS-018 | agent-02-initial-review |
| REV-DEVSECOPS-002 | LOW | DEVSECOPS | No SAST or signing | OPEN | ARGUS-028 | agent-02-initial-review |
| REV-LICENSING-002 | LOW | LICENSING | Redis licence election | OPEN | ARGUS-029 | agent-02-initial-review |
| REV-OPERATIONS-002 | LOW | OPERATIONS | Unstructured logs | OPEN | ARGUS-024 | agent-02-initial-review |
| REV-SECURITY-008 | INFO | SECURITY | Public docs and readiness detail | OPEN | ARGUS-030 | agent-02-initial-review |
| REV-ARCHITECTURE-004 | INFO | ARCHITECTURE | pgvector hard dependency | OPEN | — | agent-02-initial-review |
| REV-INTELLIGENCE-001 | INFO | INTELLIGENCE | Version matching semantics | OPEN | ARGUS-006 | agent-02-initial-review |
| REV-EXPOSURE-001 | INFO | EXPOSURE | Reachability states | OPEN | ARGUS-009 | agent-02-initial-review |
| REV-FRONTEND-001 | INFO | FRONTEND | No UI authentication | OPEN | — | agent-02-initial-review |
| REV-FUNCTIONALITY-001 | INFO | FUNCTIONALITY | Placeholder integrations route | OPEN | — | agent-02-initial-review |
