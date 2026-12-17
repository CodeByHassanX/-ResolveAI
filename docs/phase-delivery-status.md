# Phase delivery and evidence status

Date: 2026-12-17. The owner explicitly requested autonomous completion without routine questions. Routine implementation proceeded within the local public-data prototype scope. No pushes or external deployment were authorized for the new work. This record does not label unperformed interviews, user learning or production checks as complete.

| Phase | Deliverable / disposition | Evidence or remaining gate |
| --- | --- | --- |
| 1 Git/GitHub | Technical initialization complete | Published history exists; learner assessment remains pending, not silently passed |
| 2 Domain research | Desk-research deliverables prepared | Official-source documents and domain comparison; not exhaustive research |
| 3 Problem identification | Provisional data-interpretation problem | Organizational unmet need unvalidated |
| 4 Stakeholders | Proposed map prepared | No NYC stakeholder access or interviews |
| 5 Elicitation | Guide and hypothetical scenario prepared | Primary elicitation unavailable; hypothetical content not findings |
| 6 Process analysis | Documented synthesis and prototype process | Current agency operating procedure unverified |
| 7 Feasibility | Local descriptive prototype feasible | Operational, legal/reuse and user acceptance review remain scoped limitations |
| 8 Dataset selection | Genuine bounded DOT cohort obtained | Provenance, hashes and before/after aggregates; not representative of a year |
| 9 Requirements | Prototype acceptance criteria documented | docs/prototype-specification.md; no agency-approved requirements |
| 10 SRS | Prototype specification prepared | Explicit functional/non-functional criteria, boundaries and exclusions |
| 11 Architecture/database/UML | Architecture and logical schema prepared | File snapshot, API, dashboard, local SQLite annotations; Mermaid diagrams |
| 12 Data pipeline | Extraction and validation implemented | 3,693 records, safe local storage, no source mutation |
| 13 EDA | Reproducible aggregates implemented | python -m resolveai.report and dashboard; no causal findings |
| 14 ML | Simple research baselines evaluated | Time-split global/weekday medians; no operational predictive service justified |
| 15 Deep learning/NLP | Deferred on evidence | No suitable validated text task/labels; no unnecessary model |
| 16 LLM | Deferred on evidence | No validated response-generation need or approved usage |
| 17 RAG | Deferred on evidence | No approved knowledge corpus or retrieval evaluation set |
| 18 Agents/decision support | Transparent flags and human decisions implemented | Autonomous agents deferred; no agency actions |
| 19 n8n/integrations | Read-only queue API and workflow imported and executed | n8n 3.6.5 CLI returned the genuine flagged request; schedule remains unpublished |
| 20 Backend/frontend | Local implementation and API tests | FastAPI + plain HTML/CSS/JS; genuine-data browser layout and flagged filtering checked |
| 21 BI | Descriptive dashboard implemented | Daily/status counts, filters, eligible calendar-interval report |
| 22 Testing/security | Automated checks implemented | See tests and runbook; no production security certification |
| 23 Deployment/MLOps | Local server and Docker deployment verified; runbook prepared | Container healthy, UID 10001 and read-only source mount verified; production deployment and scale/recovery tests pending |
| 24 Portfolio | Runnable local prototype and honest documentation | Raw data excluded; new changes not pushed |
| 25 Interview preparation | Project-based questions and notes prepared | Learner answers/competency evaluation not completed |

## Evaluation and learning

Executed locally: 8 unittest cases passed; Python compilation and JavaScript syntax passed; Compose configuration validation passed; live /health, real-data summary, interpretation queue and OpenAPI checks passed. The browser showed 3,693 records, 28 Pending and one interpretation flag, and filtering displayed that record with duration Excluded. Human-review writes were tested against synthetic temporary fixtures, not inserted as fictional findings into the real audit log. No external messages were sent. The initially unavailable Docker engine was started; a clean Python-image build, healthy non-root container, read-only source mount and container HTTP checks passed. n8n 3.6.5 imported the workflow and executed it once successfully, returning the flagged record. The one-off execution ended; no daily schedule was published and no n8n editor service was left running. Its unused Python task-runner warning did not affect the HTTP-only workflow.

Do not assign a learner score for agent-generated implementation. Phase 1 retains its existing incomplete learner review; later cumulative learning scores remain unavailable. Technical checks support the implementation, not evidence of mastery. Actual stakeholder validation, time semantics and business impact remain unresolved risks.

## Revision notes and interview practice

- A snapshot is a view at retrieval time, not an event history. Explain why a January cohort queried later cannot reconstruct January-end backlog.
- A flag is a rule-based prompt for investigation, not a verified error. Explain the Pending-with-closure-date case without inventing its cause.
- Eligibility changes the population. Explain why closed-only duration metrics cannot describe all requests' eventual outcomes.
- MAE measures average absolute numeric error. Explain why lower retrospective MAE alone does not justify deployment.
- Features must exist at prediction time. Explain why a final agency resolution description would leak future information into an intake model.
- Human review needs a bounded action and an audit trail. Explain why saving a note must not mutate municipal records.
- UI/API tokens and origin checks protect this local demo from some browser-origin attacks; they are not production identity or role-based access control.
- Technology should follow evidence. Explain why NLP, LLMs, RAG and agents are deferred instead of claimed as completed.

## Remaining work that cannot be fabricated

Stakeholder access and acceptance; confirmation of temporal/closure semantics; independent outcomes; production security/dependency review; scale/recovery and prospective evaluation; business value; learner assessment. These require actual evidence or infrastructure. Local container and one-off n8n runtime checks passed. All feasible local prototype work is delivered without requesting routine confirmations, but all 25 phases are not honestly complete as production and learning outcomes.
