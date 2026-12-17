# ResolveAI

**Intelligent Complaint Management, Decision Support and Workflow Automation Platform**

ResolveAI is an educational, portfolio-focused project investigating how software, analytics, and AI could improve complaint handling. Development follows a staged process: validate a real problem, understand stakeholders and available data, establish simple baselines, and introduce additional technology only when justified.

## Current status

Local initialization and the initial GitHub publication are complete. At the project owner's direction, domain research and stakeholder-validation planning are underway; the Phase 1 learning review remains open. This repository contains research documentation and a small sample-download script, with no application, trained model or validated business requirement.

The selected domain is municipal non-emergency service-request management using NYC 311. The original 20-record learning sample and a bounded January 2025 extract of 3,693 DOT pothole records are saved locally; see [the inspection guide](docs/first-data-inspection.md) and [January extraction guide](docs/january-extraction-guide.md). No agency partnership or final implementation scope is approved, and these extracts do not validate the business problem.

## Problem hypothesis — unvalidated

Organizations handling complaints may struggle with inconsistent routing, limited visibility into recurring issues, and delayed resolution. Domain research and stakeholder evidence must establish whether these problems occur in a selected context, how serious they are, and which interventions would help.

## Intended users — hypotheses

- People submitting complaints.
- Staff reviewing and resolving complaints.
- Supervisors overseeing service quality and workload.
- Analysts investigating recurring problems.

The domain is municipal service-request management. Agency-specific workflows, stakeholder priorities and the need for an additional tool remain unvalidated. See the [domain research](docs/domain-recommendation.md) and [stakeholder interview plan](docs/stakeholder-interview-plan.md).

## Candidate capabilities — not committed scope

- Complaint collection, routing, prioritization, and status tracking.
- Classification, sentiment analysis, and duplicate detection.
- Recurring problem analysis and resolution-delay prediction.
- Knowledge retrieval and response suggestions with human review.
- Decision support, meaningful n8n workflow automation, and business dashboards.
- Feedback collection, evaluation, and monitoring.

Each capability requires evidence of stakeholder need, data feasibility, and measurable value before implementation. ML, deep learning, LLMs, RAG, and agents are options to evaluate, not mandatory components.

## Development principles

- Prefer free, open-source, locally hosted tools when practical.
- Establish simple operational and technical baselines first.
- Evaluate business value as well as technical performance.
- Preserve human oversight for consequential decisions and external responses.
- Validate privacy, security, permissions, and data provenance before using complaint data.
- Label synthetic examples explicitly; never represent them as genuine organizational data.
- Review each major phase before proceeding.

## Getting started

Read the [roadmap](docs/roadmap.md), [progress tracker](docs/progress-tracker.md), and [decision log](docs/decision-log.md). No application installation or execution steps are available yet.

## Repository layout

```text
README.md                 Project overview and current scope
.gitignore                Local-only files and generated content exclusions
docs/roadmap.md           Development phases and review gates
docs/progress-tracker.md  Tasks, learning evidence, and evaluations
docs/decision-log.md      Decisions, assumptions, and risks
docs/domain-research-brief.md     Historical scoping record
docs/domain-recommendation.md    Domain choice, evidence, and limitations
docs/stakeholder-interview-plan.md  Proposed roles and validation questions
docs/first-data-inspection.md       First sample observations and learning exercise
scripts/inspect-nyc311-sample.ps1   Small public-sample download (PowerShell 7.5+)
```

## Data and privacy

NYC 311 is the selected source to assess; a small public sample is stored locally under the Git-ignored data directory, with source-query and retrieval metadata. No contact information or precise locations were requested for this exercise. Raw complaint data, interview notes, credentials, and generated artifacts must remain outside version control. Broader collection or reuse still requires review of dataset terms, privacy, access and retention. Ignore rules are a convenience, not a substitute for reviewing staged changes.

## Next milestone

Validate or revise the problem hypothesis using stakeholder evidence and data feasibility, while completing the remaining Phase 1 learning review. No model development starts before problem, requirements, and data availability are validated.

## License

A project license has not yet been selected. Record the choice and rationale before inviting reuse.
