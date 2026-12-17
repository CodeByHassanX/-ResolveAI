# ResolveAI local research prototype: requirements and architecture

Date: 2026-12-17. The project owner requested autonomous implementation of the remaining work. Scope is an independent portfolio prototype using the authorized genuine January DOT pothole extract. This does not validate an organizational requirement, supersede evidence gates for advanced AI, or authorize publication and deployment to external services.

## Business context and hypothesis

Official-source research supports investigating record integrity, routing and closure interpretation in bounded contexts. Without stakeholder access we cannot establish demand for a replacement staff tool. The narrower prototype question is: what does the selected public snapshot record, and where do its statuses and dates require interpretation?

Primary prototype user: portfolio researcher/learner. Secondary hypothetical users: analysts and agency supervisors. No agency sponsor, user-acceptance sign-off or measured business benefit exists. Current process for this project: official extraction → manual record inspection → computed summaries → interpretation. Proposed local process adds reproducible checks, filtering and a human review log.

## Functional requirements and acceptance

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| FR-01 | Verify snapshot checksum, cohort membership, IDs and row count before use | Snapshot loader; tampered data rejected; genuine extract validated locally |
| FR-02 | Retain all statuses; report missing values, counts by day and eligible closed-only intervals | Summary API reconciles 3,693 rows; excludes 28 Pending cases from duration metrics |
| FR-03 | Search and filter records with bounded pagination | API and dashboard; tests cover filtering and invalid page sizes |
| FR-04 | Flag status/date inconsistencies without changing source records | Pending-with-closure-date flag; rule tested; no repair/SLA labels inferred |
| FR-05 | Save explicit human decisions and reasons locally with an append-only application history | Token-protected review API; SQLite insert-only endpoint; tests cover review and unchanged snapshot |
| FR-06 | Offer a read-only n8n integration endpoint | JSON review queue API; workflow imported and executed once successfully using n8n 3.6.5; no schedule published |
| FR-07 | Reproduce descriptive analysis and compare simple baselines | python -m resolveai.report; aggregate output in ignored artifacts/ |

The review decision is a research annotation, not approval to close a complaint, send a response, spend money, dispatch crews or modify agency data. The audit log is append-only through this app, not tamper-proof against a local database administrator. Repeated submissions create separate events rather than silently replacing history.

## Non-functional requirements and limits

- Local demonstration only: bind to 127.0.0.1, no public deployment or multi-user identity claims.
- Snapshot, review database and generated reports stay outside Git and outside container build context.
- No external AI provider, paid service or credentials needed for core functionality.
- Exact source timestamp strings retained; calendar-hour arithmetic remains a proxy pending timezone validation.
- No arbitrary file-path/static-file endpoints; allowlisted hosts; token and same-origin checks on writes; parameterized SQL; browser data rendered with textContent; restrictive content-security policy.
- No raw HTML rendering of complaint data or notes. No CORS permissions. Client errors receive bounded pagination checks; missing data returns 503 from data APIs.
- Desktop browser keyboard controls and responsive layout are provided, but no formal accessibility certification, scale benchmark, penetration test or dependency vulnerability audit is claimed.
- Runtime dependencies are pinned to versions available and exercised in this environment. Transitive versions are not locked; clean-image and security verification remain release tasks. Do not treat the pins as a statement that these are current security releases.

## Architecture

```mermaid
flowchart LR
  A[Official NYC311 API] --> B[Bounded PowerShell extraction]
  B --> C[Ignored JSON snapshot and provenance]
  C --> D[Checksum and cohort validation]
  D --> E[Read-only analysis and record API]
  E --> F[Local browser dashboard]
  F --> G[Explicit human review]
  G --> H[Token and origin checks]
  H --> I[Ignored SQLite audit log]
  E --> J[Read-only n8n queue refresh]
```

The application loads an immutable in-memory view on startup. Restart after intentionally replacing a validated snapshot. Review notes do not mutate this view. FastAPI provides typed request validation and an OpenAPI schema; plain JavaScript avoids a frontend build system. Python's standard library handles statistics and SQLite, avoiding pandas/sklearn for this baseline. A separate analysis CLI can run without the web server.

```mermaid
erDiagram
  SNAPSHOT_REQUEST ||--o{ REVIEW_EVENT : annotated_by
  SNAPSHOT_REQUEST {
    text unique_key PK
    text created_date
    text closed_date
    text status
    text resolution_description
  }
  REVIEW_EVENT {
    integer id PK
    text request_id FK
    text decision
    text note
    text created_utc
  }
```

The request entity lives in source JSON, not a SQL request table. The SQL request ID is a logical reference checked by the API, not a database foreign-key constraint. The local reviewer is not authenticated as an agency employee; do not store names or sensitive case details in notes.

## Analytical baseline evaluation

Closed eligibility requires recorded status Closed, parseable creation/closure, and nonnegative interval. Pending records remain in counts; the single Pending record with a closure date is excluded from durations. Current eligible count: 3,665; median recorded interval 22.85 hours; mean 36.34; range 0.00–8,819.80. Large values are retained, not automatically labeled mistakes or trimmed. These are not official DOT metrics or verified repair durations.

Exploratory comparison uses training creation dates before January 22 and only labels closed before that cutoff. Test requests were created January 22–31 and have eligible Closed outcomes in the retrieved snapshot. No post-cutoff closure labels enter training. Features for the second baseline use only creation weekday.

| Item | Recorded result |
| --- | ---: |
| Eligible training records | 2,403 |
| Eligible retrospective test records | 1,115 |
| Other eligible Closed records excluded by cutoff | 147 |
| Global training-median baseline test MAE | 11.03 calendar hours |
| Weekday training-median baseline test MAE | 11.45 calendar hours |

MAE means average absolute prediction error. Weekday conditioning did not improve this held-out score. No model was selected for deployment from test results, no inference endpoint was added, and no causal/business improvement is demonstrated. Selection on observed closure, one month, calendar semantics and limited history prevent an operational evaluation. A different prospective study and stakeholder-approved target would be needed for that.

## AI scope decisions

Deep learning, sentiment analysis, duplicate detection, LLM responses, RAG and agents are deferred. Available text is agency action wording, not validated citizen narratives; repeated templates are not evidence of duplicate incidents. There are no independent repair labels, sentiment labels or approved retrieval corpus. A rules-based interpretation flag and human annotation meet this prototype's current need with less unsupported inference. No automated legal, urgency, repair-success or enforcement decisions are made.

## Testing and review

Synthetic test fixtures are clearly labeled and created only in temporary directories. They cover altered snapshots, missing/negative dates, status/date exceptions, chronology of baseline labels, filters, pagination, host rejection, local review token/origin requirements, database writes and missing-data behavior. Real data is inspected locally and is not required for CI. API/schema and live localhost checks are recorded in the delivery status; container/n8n execution and external user acceptance are separate checks.
