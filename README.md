# ResolveAI

**Intelligent Complaint Management, Decision Support and Workflow Automation Platform**

ResolveAI is an educational, portfolio-focused project investigating how software, analytics, and AI could improve complaint handling. Development follows a staged process: validate a real problem, understand stakeholders and available data, establish simple baselines, and introduce additional technology only when justified.

## Current status

ResolveAI now has a runnable local research prototype: a dashboard, record search, transparent interpretation flags, a human-review log, and reproducible descriptive analysis. It uses genuine public records and does not modify agency data. An exploratory statistical-baseline comparison is included; no operational prediction model is deployed.

The project owner requested autonomous implementation. Primary stakeholder validation and the Phase 1 learner assessment remain incomplete; this is an independent portfolio prototype with explicitly provisional business requirements. See the [phase delivery status](docs/phase-delivery-status.md) for completed, deferred and blocked work.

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

Open the [home page](http://127.0.0.1:8000/) to choose [Submit a complaint](http://127.0.0.1:8000/demo/submit), [Track a complaint](http://127.0.0.1:8000/demo/track) or the [staff workspace](http://127.0.0.1:8000/demo/staff). Genuine NYC analysis is now at [/research](http://127.0.0.1:8000/research). See the [interface guide](docs/interface-redesign.md).

The [Lahore demo guide](docs/lahore-demo-guide.md) explains the Waste not collected category, fixed fictional Lahore area and Waste Collection Demo Team. This local demo does not contact a Pakistani authority.

Start with the [ten-minute prototype walkthrough](docs/prototype-walkthrough.md): submit a fictional complaint, assign a demo team, update its status and track the result. The general workflow remains available alongside the fictional Lahore pilot.

The [local demo complaint service](http://127.0.0.1:8000/demo) provides a complaint form, random tracking number, staff status updates, demo team assignment, an Unassigned filter and assignment history. It uses a separate demo database and never sends complaints to NYC. See [submission and staff instructions](docs/demo-complaint-workflow.md). The research dashboard continues to use genuine NYC records only.

With Python 3.11+ and the authorized local snapshot available:

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python -m resolveai.report
python -m uvicorn resolveai.app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Use the [runbook](docs/runbook.md) for a virtual environment, extraction on a new checkout, Docker, n8n and recovery. No raw data is included in this repository. Core analysis uses Python's standard library; the local API uses FastAPI and Uvicorn. The browser interface needs no frontend build tools or external AI service.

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
scripts/extract-nyc311-january.ps1  Validated bounded extraction (PowerShell 7.5+)
resolveai/                         Snapshot analysis, API, review log and report CLI
web/                               Local dashboard HTML, CSS and JavaScript
tests/                             Clearly labeled synthetic-fixture checks
workflows/                         Inactive n8n review-queue workflow
compose.yaml                       Local-only container configuration
```

## Data and privacy

NYC 311 is the selected source to assess; a small public sample is stored locally under the Git-ignored data directory, with source-query and retrieval metadata. No contact information or precise locations were requested for this exercise. Raw complaint data, interview notes, credentials, and generated artifacts must remain outside version control. Broader collection or reuse still requires review of dataset terms, privacy, access and retention. Ignore rules are a convenience, not a substitute for reviewing staged changes.

## Next milestone

Review the local prototype and the [specification](docs/prototype-specification.md). Docker build, local container health and a one-off n8n workflow execution passed. Advanced AI, external stakeholder acceptance and production deployment remain gated by validated needs, appropriate data and security/acceptance evidence; see the [phase status](docs/phase-delivery-status.md). The [learning guide](docs/learning-guide.md) explains the implementation in simple English.

## License

A project license has not yet been selected. Record the choice and rationale before inviting reuse.
