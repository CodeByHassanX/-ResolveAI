# ResolveAI concepts and interview preparation

This guide explains the delivered prototype. Reading it is not a completed assessment, and the examples below are explanations rather than stakeholder findings.

## Complaint workflow

A resident reports missed waste collection and receives a private number. Staff assign a team and record progress. The team answers **who is responsible**. The status answers **what stage the report has reached**. A change to either appears in its own history.

**Why check versions?** Two staff members open version 3. One assigns a team and saves version 4. The other tries to update version 3. The server rejects the second save so that staff can review the new information first.

**Why keep the first resolution?** If staff reopen a complaint, residents can still see when it was marked resolved and why it returned to review.

## Research workflow

1. A download script requests only one month of one category from the official source.
2. It checks counts, saves the records and records where they came from.
3. Python validates that local data, computes descriptive summaries and flags one type of inconsistency.
4. A local website lets you browse the records and save your interpretation separately.
5. An optional n8n workflow can periodically read the interpretation queue; it cannot change NYC records or send messages.

## Important concepts in plain English

| Concept | Meaning | Example in this project |
| --- | --- | --- |
| Requirement | A behavior we agree the product must provide | The prototype must show all recorded statuses; an agency has not approved this as its requirement |
| Hypothesis | A claim that needs evidence | Better queue visibility might help staff; not established by a dashboard demo |
| Cohort | Records selected by an explicit rule | DOT pothole requests created in January 2025, regardless of later status |
| Snapshot | Values captured at a particular time | A request created in January may have a status updated much later |
| Provenance | A record of where data came from | URL, filter, retrieval time and checksum |
| Checksum | A fingerprint for file comparison | Detect a file changed relative to its saved hash; not proof a repair occurred |
| Missingness | Information absent from a record | No closure date is not the same thing as a verified open request |
| Selection bias | The chosen records differ systematically from the target population | Downloading only closed records hides requests without observed closure |
| Median | The middle value after sorting | A simple constant prediction based on training intervals |
| MAE | Average absolute difference between prediction and observed target | An 11-hour MAE describes numeric error on a defined test subset, not business value |
| Leakage | Using information unavailable at the decision time | A final agency explanation cannot be used to predict at intake |
| API | A structured interface between programs | The dashboard asks /api/summary for numbers; n8n reads the review queue |
| Audit trail | Recorded history of actions | A local review note includes decision, reason and UTC save time |

## Why these tools?

FastAPI supplies typed request validation and a schema without building a custom web framework. Next.js renders the pages and forwards browser API calls to FastAPI. The browser controllers handle forms, language switching and queue updates. Python's statistics module is sufficient for median baselines, so sklearn is not needed for this version. SQLite is appropriate for a local review log; a shared production system would require identity, concurrency, deployment and recovery design beyond this demonstration.

Docker packages the application environment. It does not automatically make the application production-ready or securely authenticated. The optional n8n workflow reads the queue on demand and includes an inactive schedule; it does not turn an unvalidated rule into a reliable decision-maker.

## Interview practice with answer guidance

**Why not call the target repair time?** Creation and closure are recorded events. Their difference can include waiting, administrative steps and recording behavior; independent repair outcomes are absent.

**Why were 28 Pending records excluded from duration summaries?** The defined target requires recorded Closed status and valid dates. Pending rows remain in cohort counts, including one with a closure date, rather than being relabeled or silently removed.

**How was leakage reduced in the baseline?** Training labels must be observed before the January 22 cutoff. Test creation dates are later. Only creation weekday is used in the conditional median. Remaining limitations include observed-closure selection, a single month and unresolved time semantics.

**Why not choose weekday medians?** In the exploratory split they did not improve MAE over the global median. More complexity has no demonstrated advantage here, and neither result justifies operational deployment.

**Why no sentiment model or RAG?** The current text is agency action wording, not a validated sentiment dataset. There is no approved retrieval corpus or answer-evaluation set. Adding those components would require a justified task and evidence.

**How does human review work?** A person sees a flagged record and saves a reasoned local annotation. The source record stays unchanged. This is not an authenticated agency approval or a complaint closure.

**What would you improve before real deployment?** Stakeholder validation, verified outcomes/time semantics, broader data evaluation, identity and roles, dependency/security review, TLS, request limits, backups, monitoring and prospective acceptance criteria. Do not claim these are done just because tests pass.

## Key points for review

- Closed status is not independent resolution proof.
- A snapshot is not a full history.
- Missing dates stay visible; they are not zero.
- Validate the population before computing a metric.
- Train only on information available at the time.
- Compare simple baselines before adding complexity.
- Flags prompt review; they do not prove errors.
- Raw data, local notes and credentials stay out of Git.
- Report verified work and remaining limits separately.

---

[Documentation index](README.md) · [Project overview](../README.md)
