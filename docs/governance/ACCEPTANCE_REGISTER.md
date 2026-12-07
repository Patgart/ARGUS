# Implementation acceptance register

| ID | Task | Revision | Outcome | Release eligibility | Record |
| --- | --- | --- | --- | --- | --- |
| ACC-0001 | ARGUS-020, ARGUS-031 | `1fe568a` | ACCEPTED_WITH_LIMITATIONS for the internal model and synthetic development. Maintainer baseline sign-off pending | Open pending baseline and release gates | [Core model and finding lifecycle](acceptance/ACC-0001-core-model.md) |
| ACC-0002 | ARGUS-014a, ARGUS-014b, ARGUS-014c | `1fe568a` (includes `bd33416`) | ACCEPTED_WITH_LIMITATIONS for implementation review | Hosted rebuild, Prometheus gate and release acceptance open | [Runtime image remediation](acceptance/ACC-0002-runtime-images.md) |
| ACC-0003 | ARGUS-004 | `0a4479e` | ACCEPTED_WITH_LIMITATIONS for isolated fixtures | Core baseline sign-off and integration validation pending | [Synthetic inventory](acceptance/ACC-0003-synthetic-inventory.md) |
| ACC-0004 | ARGUS-023 | Revision 3, ending at `dcb0220` | ACCEPTED_WITH_LIMITATIONS for the isolated revision | Integrate and verify on the exact candidate | [Broker privilege isolation](acceptance/ACC-0004-broker-privileges.md) |
| ACC-0005 | ARGUS-014d, ARGUS-014 | `3e03487`, hosted evidence verified at `2db5d3d` | ACCEPTED_WITH_LIMITATIONS for stock monitoring | Final hosted evidence and target-volume checks pending | [Prometheus LTS](acceptance/ACC-0005-prometheus-lts.md) |
| ACC-0006 | ARGUS-027 | `535d2dc` | ACCEPTED_WITH_LIMITATIONS for safety-fix integration | Candidate regression and staged recovery pending | [Recovery tooling](acceptance/ACC-0006-recovery-tooling.md) |
| ACC-0007 | ARGUS-025 | `16e191c` and `2ea25a5` | CHANGES_REQUIRED | Phase 1. Keep isolated pending fixes and transport verification | [Job contract implementation](acceptance/ACC-0007-job-contract.md) |

Local engineering completion recorded in the backlog is input to acceptance. Requirements judged at release level are tracked in the [release register](RELEASE_REGISTER.md).
