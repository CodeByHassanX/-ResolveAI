# ResolveAI documentation

**For a quick review**, start with the [project overview](../README.md), then check the [architecture](architecture.md) and [Lahore scenario results](lahore-pilot-acceptance-results.md).

**To reproduce the analysis**, follow the [extraction guide](january-extraction-guide.md) and [runbook](runbook.md). The repository excludes the public-data snapshot and all local complaint records.

The Lahore demo uses fictional reports. The NYC research uses public records. Technical tests verify behavior in the prototype. No stakeholder interviews, municipal endorsement or measured service improvements are claimed.

## Product and engineering

- [Resident registration](resident-registration.md) covers the isolated preview, password hashing, account privileges and tests.

| Document | Purpose |
| --- | --- |
| [System architecture](architecture.md) | Trace a complaint and a research record through the system. |
| [Local setup and recovery](runbook.md) | Start the app, load research data and run the optional workflow. |
| [PostgreSQL development](../postgres-dev/README.md) | Start and verify the isolated environment without changing SQLite. |
| [General walkthrough](prototype-walkthrough.md) | Try the resident and staff roles with a fictional pothole. |
| [Complaint workflow](demo-complaint-workflow.md) | Review permissions, transitions, assignments and storage. |
| [Authentication and role-based access](authentication-and-access-requirements.md) | Review proposed permissions, account recovery and ownership decisions before implementation. |
| [Inactive team permissions](inactive-team-permissions.md) | Review deactivation, access removal, reactivation and 12 isolated workflow tests. |
| [Interface design](interface-redesign.md) | Check navigation, mobile behavior and browser verification. |
| [General workflow tests](prototype-test-results.md) | Inspect the original end-to-end checks and tracking fix. |

## Lahore pilot

| Document | Purpose |
| --- | --- |
| [Service selection](pakistan-adaptation-plan.md) | Review published service information and gaps in local evidence. |
| [Pilot requirements](lahore-pilot-requirements.md) | Compare the five scenarios with the proposed language support. |
| [Waste collection demo](lahore-demo-guide.md) | Submit, assign and track one fictional report. |
| [Scenario results](lahore-pilot-acceptance-results.md) | Inspect expected outcomes, observed results and limitations. |
| [Resident review request](problem-still-exists-requirements.md) | Try both staff outcomes and inspect the review history. |

## NYC 311 research

| Document | Purpose |
| --- | --- |
| [Initial scoping](domain-research-brief.md) | Historical candidate list and early access constraints. |
| [Domain comparison](domain-recommendation.md) | Understand why the project selected NYC 311. |
| [Problem hypothesis](problem-validation-notes.md) | Separate published facts from claims that still need testing. |
| [Interview plan](stakeholder-interview-plan.md) | Identify roles, neutral questions and evidence to collect. |
| [Supervisor scenario](supervisor-interview-scenario.md) | Rehearse a hypothetical interview. No responses were collected. |
| [Oversight findings](official-oversight-and-workflow-findings.md) | Check the scope and dates of agency-specific evidence. |

## Data and evaluation

| Document | Purpose |
| --- | --- |
| [Field reference](data-evidence-mapping.md) | Connect API identifiers to measurable questions. |
| [Sample inspection](first-data-inspection.md) | Reproduce the 20-record exercise. |
| [Sample results](sample-inspection-results.md) | Understand the limitations of selecting the earliest requests. |
| [Cohort design](broader-sample-plan.md) | Review inclusion rules and daily count checks. |
| [January extraction](january-extraction-guide.md) | Reproduce the bounded extract and check provenance. |
| [Research specification](prototype-specification.md) | Review analytical definitions, acceptance criteria and model baselines. |

## Project management

| Document | Purpose |
| --- | --- |
| [Roadmap](roadmap.md) | Identify the next decisions and prerequisites. |
| [Phase evidence](phase-delivery-status.md) | Check all 25 learning and delivery phases. |
| [Decision log](decision-log.md) | Review design choices, assumptions and risks. |
| [Milestones](progress-tracker.md) | Follow completed work and remaining assessments. |
| [Interview preparation](learning-guide.md) | Practice explaining the design and its trade-offs. |
