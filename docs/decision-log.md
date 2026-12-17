# Decisions, assumptions and risks

## Decisions

| ID | Date | Decision | Rationale | Alternatives | Status |
| --- | --- | --- | --- | --- | --- |
| D-001 | 2026-12-16 | Use main as the initial local branch | Explicit user instruction; predictable project convention | Inherited master default | Implemented |
| D-002 | 2026-12-16 | Set origin to CodeByHassanX/-ResolveAI | User-designated official repository | Create another repository | Implemented |
| D-003 | 2026-12-16 | Begin with README, ignore rules and three planning records | Establish traceability without premature application structure | Scaffold a complete application now | Implemented |
| D-004 | 2026-12-16 | Treat business problems and capabilities as hypotheses | No stakeholder evidence or domain selection yet | Assume all candidate features are requirements | Active |
| D-005 | 2026-12-16 | Keep datasets, credentials and generated artifacts out of Git | Reduce accidental exposure and repository size | Commit raw data and outputs | Active; staged review still required |
| D-006 | 2026-12-16 | Defer stack, dataset and license choices | Choices need requirements, feasibility and reuse considerations | Select technologies and license immediately | Pending evidence |
| D-007 | 2026-12-16 | Require approval before major modifications or pushes | Explicit user instruction | Automatic publication | Active |
| D-008 | 2026-12-16 | Prepare initialization without committing or pushing | User requested local setup and files; first commit remains a learning task | Commit immediately | Implemented |
| D-009 | 2026-12-16 | Review initialization and create the first local commit | User explicitly authorized a local commit after review; publication remains deferred | Keep files uncommitted | Approved; supersedes D-008 for committing only |
| D-010 | 2026-12-16 | Publish the initial commit to official main | User explicitly requested the push; remote commit hash verified against local HEAD | Keep the initial commit local | Implemented; supersedes publication deferral for this commit only |
| D-011 | 2026-12-16 | Proceed with municipal service-request management using NYC 311 | User accepted the domain recommendation and requested stakeholder validation planning | CFPB or an unidentified local organization | Domain selected; agency, data suitability and business requirements remain open |

## Open assumptions

Sequencing decision, 2026-12-17: the owner requested a prototype first and Pakistan adaptation afterward. Use the existing isolated demo complaint workflow for a complete resident/staff walkthrough before choosing a Pakistani city, local team names or an official integration. Walkthrough instructions are in docs/prototype-walkthrough.md; owner acceptance and local requirements remain pending.

Implementation decisions on 2026-12-17: the owner requested autonomous local completion without routine questions, retaining no-push and data-exclusion constraints. Deliver a local research prototype with transparent rules, descriptive analysis and statistical baselines. Keep SQLite human-review events separate from the source snapshot. Advanced AI remains deferred because no validated language task, retrieval corpus or independent repair labels are available. These decisions authorize no agency actions, outbound messages or fabricated stakeholder findings.

| ID | Assumption or question | Validation needed |
| --- | --- | --- |
| A-001 | Complaint handling has a material problem in a suitable domain | Credible domain research and stakeholder evidence |
| A-002 | Suitable genuine data can be used lawfully and practically | Dataset provenance, license, access and privacy assessment |
| A-003 | Automation or AI offers value beyond a simple workflow | Baseline and business outcome comparison |
| A-004 | Selected workflows can support meaningful n8n integration | Stakeholder-approved process and integration assessment |

## Initial risks

| ID | Risk | Current response |
| --- | --- | --- |
| R-001 | Scope expands across too many AI techniques | Validate needs; use review gates and simple baselines |
| R-002 | Complaint text exposes personal or confidential information | Do not collect or commit raw complaints before privacy review |
| R-003 | Available data does not match the chosen problem | Validate feasibility before modeling |
| R-004 | AI suggestions are incorrect or inappropriate | Design evaluation and human oversight before use |
| R-005 | Credentials enter version control | Ignore common credential paths and inspect staged content |
| R-006 | Public commit metadata exposes an unwanted email address | Review local Git identity before the first commit |
