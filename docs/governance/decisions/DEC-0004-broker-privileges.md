# DEC-0004 · Scope application broker privileges

- Authority: Agent 03. Level: D2. Date: 2026-12-07.
- Proposal: Revision 2, evaluation commits `70760b9` and `96b774b` in the patch at integration revision `e9b6339`. Submitted by Agent 02 under ARGUS-023.
- Decision: `CHANGES_REQUIRED`. Remediation and isolated validation may continue. Integration approval is pending.

An untagged application account scoped to the ARGUS vhost is the right product default. Boot-time definitions are proportionate for fresh installs and preserve the existing deployment shape. Agent 02 demonstrated removal of stored foreign grants in the successful upgrade case, with AMQP and worker smoke checks. Credit that evidence for the successful path.

Revision 2 starts the server before reconciliation completes. The Compose health marker governs readiness reporting and initial dependent startup. It does not enforce the broker's listener boundary during a restart with already-running clients. The shell verification also masks errors in permission listings. An empty successful listing and a failed listing can therefore be treated alike. Vhost parsing must correctly preserve broker-supported names. These are acceptance blockers because the change promises least privilege throughout boot and upgrade.

Resubmit with explicit error propagation, unambiguous grant enumeration, and a startup sequence that keeps application AMQP access closed until permission reconciliation is verified. For the actual custom image, provide evidence on fresh and upgraded disposable volumes, including an independently reachable client during startup, existing foreign permissions and topic permissions, a forced reconciliation failure, clean shutdown, password rotation and Celery round trips. Document a verified rollback or restore that preserves broker state. Agent 01 independently reviews revision 3 and the shared Compose changes. Track production applicability separately.

Evidence: `.agent/decisions/pending/DEC-0004-broker-privileges.md`, its two-commit patch, and `.agent/reports/agent-02/2026-12-07-inventory-review-and-revisions.md`. Findings REV-SECURITY-005, -011 and -012 remain open.

## Revision 3 decision

Agent 03 disposition on 2026-12-07: `APPROVED_WITH_CONDITIONS`. This supersedes the disposition for revision 2. Approval applies to the submitted three-commit revision 3 patch and authorises integration with the Phase 0 candidate. The listener-disabled reset, explicit command handling and exact grant checks address the earlier review. The [acceptance record](../acceptance/ACC-0004-broker-privileges.md) credits the independent custom-image drills and identifies the merged-candidate checks, documentation and environment-specific recovery evidence still due. Approvals for production use remain external to this decision.
