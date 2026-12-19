# Phase delivery and evidence status

**Reviewed 2026-12-17.** This register covers the original 25 phases. A local demonstration establishes technical feasibility only. The [tracker](progress-tracker.md) summarizes delivery and the [roadmap](roadmap.md) identifies open decisions.

| Phase | Deliverable / disposition | Evidence or remaining gate |
| --- | --- | --- |
| 1 Git/GitHub | Technical initialization complete | Published history exists; learner assessment remains pending, with four concepts still unassessed |
| 2 Domain research | Desk-research deliverables prepared | Official-source documents and domain comparison; not exhaustive research |
| 3 Problem identification | Provisional data-interpretation problem | Organizational unmet need unvalidated |
| 4 Stakeholders | Proposed map prepared | No NYC stakeholder access or interviews |
| 5 Elicitation | Guide and hypothetical scenario prepared | Primary elicitation unavailable; hypothetical content not findings |
| 6 Process analysis | Documented synthesis and prototype process | Current agency operating procedure unverified |
| 7 Feasibility | Local descriptive prototype feasible | Operational, legal/reuse and user acceptance review remain scoped limitations |
| 8 Dataset selection | Genuine bounded DOT cohort obtained | Provenance, hashes and before/after aggregates; not representative of a year |
| 9 Requirements | Prototype acceptance criteria documented | [Research specification](prototype-specification.md) and [pilot requirements](lahore-pilot-requirements.md) remain independent proposals |
| 10 SRS | Prototype specification prepared | Explicit functional/non-functional criteria, boundaries and exclusions |
| 11 Architecture/database/UML | Architecture and logical schema prepared | [System diagrams](architecture.md), separate SQLite stores and a read-only snapshot |
| 12 Data pipeline | Extraction and validation implemented | 3,693 records, safe local storage, no source mutation |
| 13 EDA | Reproducible aggregates implemented | python -m resolveai.report and dashboard; no causal findings |
| 14 ML | Simple research baselines evaluated | Time-split global/weekday medians; no operational predictive service justified |
| 15 Deep learning/NLP | Deferred on evidence | No suitable validated text task/labels; no unnecessary model |
| 16 LLM | Deferred on evidence | No validated response-generation need or approved usage |
| 17 RAG | Deferred on evidence | No approved knowledge corpus or retrieval evaluation set |
| 18 Agents/decision support | Transparent flags and human decisions implemented | Autonomous agents deferred; no agency actions |
| 19 n8n/integrations | Read-only queue API and workflow imported and executed | n8n 3.6.5 CLI returned the genuine flagged request; schedule remains unpublished |
| 20 Backend/frontend | Local implementation and API tests | Next.js, FastAPI, [resident and staff screens](interface-redesign.md) and the NYC dashboard |
| 21 BI | Descriptive dashboard implemented | [Bilingual staff overview](demo-complaint-workflow.md#complaint-overview) for fictional complaints and separate daily counts and interval statistics for NYC research |
| 22 Testing/security | Automated checks implemented | [Five fictional scenarios](lahore-pilot-acceptance-results.md) passed. Production security review remains open |
| 23 Deployment/MLOps | Local server and Docker deployment verified; runbook prepared | Container healthy, UID 10001 and read-only source mount verified; production deployment and scale/recovery tests pending |
| 24 Portfolio | Runnable local prototype and honest documentation | [Documentation index](README.md) and reproducible local setup. Raw data excluded |
| 25 Interview preparation | Project-based questions and notes prepared | Learner answers/competency evaluation not completed |

## Verification by milestone

**Lahore pilot.** The disputed-resolution milestone recorded 25 Python and 12 Node.js tests passing. The [scenario report](lahore-pilot-acceptance-results.md) separates browser checks from automated tests. Staff can reopen reports. The subsequent [resident review workflow](problem-still-exists-requirements.md) adds two staff outcomes and a separate request history.

**Original research milestone.** Eight Python tests, syntax checks and Compose validation passed. The dashboard displayed 3,693 records, 28 Pending and one interpretation flag. Filtering showed the flagged record with its duration excluded. Review-write tests used temporary synthetic fixtures.

**Local deployment.** The container passed HTTP checks as a non-root user with a read-only source mount. A single n8n CLI execution returned the flagged record. The HTTP workflow completed despite a warning about its unused Python task runner. No schedule was published.

Phase 1 retains its existing incomplete learner review; later cumulative learning scores remain unavailable. Technical checks support the implementation, not evidence of mastery. Actual stakeholder validation, time semantics and business impact remain unresolved risks.

## Revision notes and interview practice

- A snapshot is a view at retrieval time, not an event history. Explain why a January cohort queried later cannot reconstruct January-end backlog.
- A flag is a rule-based prompt for investigation, not a verified error. Explain the Pending-with-closure-date case without inventing its cause.
- Eligibility changes the population. Explain why closed-only duration metrics cannot describe all requests' eventual outcomes.
- MAE measures average absolute numeric error. Explain why lower retrospective MAE alone does not justify deployment.
- Features must exist at prediction time. Explain why a final agency resolution description would leak future information into an intake model.
- Human review needs a bounded action and an audit trail. Explain why saving a note must not mutate municipal records.
- UI/API tokens and origin checks protect this local demo from some browser-origin attacks; they are not production identity or role-based access control.
- Technology should follow evidence. Explain why NLP, LLMs, RAG and agents are deferred instead of claimed as completed.

## Outstanding evidence

Stakeholder acceptance, closure semantics, independent repair outcomes and measured business value remain open. Production use would also require a security and dependency review, load testing and recovery exercises. See the [learning tracker](progress-tracker.md) for the separate assessment record.

---

[Documentation index](README.md) · [Project overview](../README.md)
