# Decisions, assumptions and risks

## Decisions

| ID | Date | Decision | Rationale | Alternatives | Status |
| --- | --- | --- | --- | --- | --- |
| D-001 | 2026-12-16 | Use main as the initial local branch | Explicit user instruction; predictable project convention | Inherited master default | Implemented |
| D-002 | 2026-12-16 | Set origin to CodeByHassanX/-ResolveAI | User-designated official repository | Create another repository | Implemented |
| D-003 | 2026-12-16 | Begin with README, ignore rules and three planning records | Establish traceability without premature application structure | Scaffold a complete application now | Implemented |
| D-004 | 2026-12-16 | Treat business problems and capabilities as hypotheses | Stakeholder evidence remains limited | Assume all candidate features are requirements | Active |
| D-005 | 2026-12-16 | Keep datasets, credentials and generated artifacts out of Git | Reduce accidental exposure and repository size | Commit raw data and outputs | Active; staged review still required |
| D-006 | 2026-12-16 | Defer stack, dataset and license choices | Choices need requirements, feasibility and reuse considerations | Select technologies and license immediately | Stack and cohort selected in D-012. License pending |
| D-007 | 2026-12-16 | Require approval before major modifications or pushes | Explicit user instruction | Automatic publication | Active |
| D-008 | 2026-12-16 | Prepare initialization without committing or pushing | Separate setup from the initial review | Commit immediately | Implemented |
| D-009 | 2026-12-16 | Review initialization and create the first local commit | Review the snapshot before publication | Keep files uncommitted | Approved; supersedes D-008 for committing only |
| D-010 | 2026-12-16 | Publish the initial commit to official main | User explicitly requested the push; remote commit hash verified against local HEAD | Keep the initial commit local | Implemented; supersedes publication deferral for this commit only |
| D-011 | 2026-12-16 | Proceed with municipal service-request management using NYC 311 | User accepted the domain recommendation and requested stakeholder validation planning | CFPB or an unidentified local organization | DOT selected for analysis only. Business requirements remain open |
| D-012 | 2026-12-17 | Select the January DOT cohort and Python, FastAPI and SQLite | Reproduce a bounded analysis locally | Hosted database and analytics service | Implemented. License remains open under D-006 |
| D-013 | 2026-12-17 | Separate source records, analyst notes and fictional complaints | Preserve provenance and prevent contamination of metrics | Shared mutable dataset | [Implemented](architecture.md) |
| D-014 | 2026-12-17 | Keep assignments and status changes under one version counter | Prevent a stale staff view from overwriting another update | Last write wins | [Implemented](demo-complaint-workflow.md) |
| D-015 | 2026-12-17 | Test a general prototype before adapting missed waste collection to Lahore | Isolate workflow behavior from local assumptions | Assume official routing rules | [Tested locally](lahore-pilot-acceptance-results.md) |
| D-016 | 2026-12-17 | Keep interpretation flags and staff decisions transparent | No validated prediction target or approved knowledge base | Automated routing or generated replies | [AI deferred](prototype-specification.md) |
| D-017 | 2026-12-17 | Separate Next.js and FastAPI | Organize screen development independently of data and business rules | Serve HTML from Python | [Implemented locally](architecture.md#service-boundary) |

## Open assumptions

The [resident dispute rules](problem-still-exists-requirements.md) are implemented locally. Whether one review request per resolution meets resident needs remains unvalidated.

| ID | Assumption or question | Validation needed |
| --- | --- | --- |
| A-001 | Complaint handling has a material problem in a suitable domain | Credible domain research and stakeholder evidence |
| A-002 | Suitable genuine data can be used lawfully and practically | Dataset provenance, license, access and privacy assessment |
| A-003 | Automation or AI offers value beyond a simple workflow | Baseline and business outcome comparison |
| A-004 | Selected workflows can support meaningful n8n integration | Stakeholder-approved process and integration assessment |

## Risk register

| ID | Risk | Current response |
| --- | --- | --- |
| R-001 | Scope expands across too many AI techniques | Validate needs; use review gates and simple baselines |
| R-002 | Complaint text exposes personal or confidential information | Do not collect or commit raw complaints before privacy review |
| R-003 | Available data does not match the chosen problem | Validate feasibility before modeling |
| R-004 | AI suggestions are incorrect or inappropriate | Design evaluation and human oversight before use |
| R-005 | Credentials enter version control | Ignore common credential paths and inspect staged content |
| R-006 | Public commit metadata exposes an unwanted email address | Check author identity before publication |

---

[Documentation index](README.md) · [Project overview](../README.md)
