# ARGUS product governance

Agent 02 leads technical planning, implementation and integration. Agent 03 owns product priorities, critical decision review, implementation acceptance and release recommendations. The human project owner retains final authority. ARGUS is self-hosted and vendor-independent. Deterministic systems establish authoritative facts. Optional AI may explain evidence within the caller's permissions. Production integrations default to read-only access.

| Level | Scope | Authority and action |
| --- | --- | --- |
| D0 | Routine reversible change inside approved boundaries | Development agent proceeds with normal testing and cross-review. |
| D1 | Significant technical decision inside the approved architecture | Development agent documents the decision, adds an ADR when it crosses modules, and informs Agent 03. |
| D2 | Core architecture, privilege and trust boundaries, authoritative data rules, critical migration, production write capability, external AI integration or significant scope change | Agent 03 records approval before implementation or integration. Isolated reversible evaluation may gather evidence. Any existing maintainer gate remains in effect. |
| D3 | Licensing strategy, legal exceptions, production changes or scanning, material residual risk, external disclosure of confidential data, publication, paid commitments, or irreversible strategic decisions | Human owner explicitly authorises. Agent 03 records `HUMAN_APPROVAL_REQUIRED` pending that decision. |

Use the lowest applicable level. Submit D2 and D3 requests in the pending queue (`.agent/decisions/README.md`). Agent 03 checks evidence, realistic alternatives and the impact on users. When comparison helps, score each criterion from 1 to 5 with a rationale. Use security and data protection 25%, product value 20%, architectural compatibility and reliability 15% each, maintainability 10%, and operational complexity, implementation complexity and scalability 5% each.

### Approval gates

Block, reject or escalate proposals with unauthorised production activity, scanning or external data transfer, uncontrolled credentials, unrestricted AI tools, shell commands or Docker socket access, broken authorisation, unacceptable data loss, critical licence conflicts, critical migrations without rollback, introduced critical vulnerabilities, unauthorised weakening of controls or misleading evidence. Raise material residual risk to the human owner. Record disagreements with both agents' arguments, source evidence, alternatives, the outcome and any validation required.

Record scope and proposal version, reviewed commit, authority, rationale, conditions, evidence, residual risk and reassessment triggers in the [decision register](DECISION_REGISTER.md) and its linked records. Outcomes are `APPROVED`, `APPROVED_WITH_CONDITIONS`, `CHANGES_REQUIRED`, `REJECTED`, `DEFERRED`, `BLOCKED`, `REQUIRES_VALIDATION`, `HUMAN_APPROVAL_REQUIRED` and `SUPERSEDED`. Silence confers no approval. Reassess material changes to scope, assumptions, dependencies or risk.

### Implementation and release

Record design approval, implementation authorisation, verified implementation acceptance and release eligibility independently. Verify criteria against the exact revision with source, test, migration and runtime evidence. Obtain cross-review for critical changes and identify unavailable evidence. The [acceptance register](ACCEPTANCE_REGISTER.md) records `ACCEPTED`, `ACCEPTED_WITH_LIMITATIONS`, `CHANGES_REQUIRED`, `REJECTED`, `BLOCKED`, `REQUIRES_INDEPENDENT_REVIEW` or `REQUIRES_HUMAN_APPROVAL`. A limited acceptance identifies impact, risk, owner, follow-up and closure evidence.

Before approving a release, verify required security fixes, tests, image builds and scans, SBOMs, installation, migrations, upgrade and rollback, licensing and notices, accurate release and operator docs, independent reviews and required approvals. The [release register](RELEASE_REGISTER.md) records `RELEASE_APPROVED`, `RELEASE_APPROVED_WITH_CONDITIONS`, `RELEASE_BLOCKED`, `RELEASE_REJECTED` or `HUMAN_APPROVAL_REQUIRED`. Publication, push and deployment require their own authorisation.

### Operating cycle

On each significant change, synchronise the integration branch, review agent reports and open findings, assess pending requests, check implementation evidence, and update the registers, backlog and roadmap. Record ownership in the task board and decisions in agent messages. Track open high and critical findings, unmet approval conditions, verified user capabilities and deployment evidence. Report findings with their scope and evidence. Use the existing coordination protocol (`.agent/README.md`).

AI proposals must demonstrate opt-in configuration, local inference, enforced data classification and permissions, secret exclusion, explicit provider routing with no silent external fallback, untrusted output validation and independently authorised tool access. AI outputs must be attributed and cannot change infrastructure, accept risk or set authoritative finding state.
