# NYC 311: official oversight and workflow findings

Research date: 2026-12-16. Method: desk research of official audit reports, agency responses and published workflow descriptions. The project owner reports no access to NYC311 stakeholders. No interviews, operational access, dataset profiling or independent reproduction of audit tests has occurred.

## Evidence rules and limitations

- An audit finding is evidence about the agency, process and period examined, not proof of a current citywide condition.
- Agency responses are attributed statements, not independent confirmation of remediation. Disagreements are retained below.
- Publication dates come from report covers, not search-engine date labels or filenames. In particular, A3 is dated December 2025 despite a URL containing 2026.
- Findings were reviewed in extracted PDF text, including scope and relevant response sections. No visual interpretation of diagrams is claimed. This is a selected-source review, not an exhaustive audit inventory.
- Current remediation status for the cited findings has not been established. No absence of a newer report is claimed.

## Oversight evidence register

Page references below are printed report pages; PDF viewer page numbers differ. All report descriptions are paraphrased.

| ID and official source | Date and examined scope | Attributed findings | Response, limitations and relevance |
| --- | --- | --- | --- |
| **A1 — [TLC complaint-processing controls audit, MD18-056A](https://comptroller.nyc.gov/wp-content/uploads/documents/MD18_056A.pdf)**; executive summary pp. 1–2, discussion pp. 6–7, closure pp. 16–17 | Issued June 27, 2018; scope July 1, 2016–June 30, 2017; TLC consumer complaints | Auditors identified input, processing, access and documentation weaknesses, plus differences between agency-system and 311 closure dates affecting timeliness reporting. | TLC agreed with 12 of 14 recommendations but disputed the overall conclusion and argued the report did not identify actual failures to follow up. Auditors distinguished control risk from proven missed action. Historical evidence for validating data controls and closure meaning, not proof of current missed cases. |
| **A2 — [DOT street-name-sign follow-up audit, MD19-082F](https://comptroller.nyc.gov/wp-content/uploads/documents/MD19_082F.pdf)**; scope p. 6, follow-up pp. 10–15, new issues pp. 19–23, addendum | Issued August 13, 2020; primary scope July 1, 2017–June 30, 2019; field observations September–October 2019; standard street name signs | Auditors reported incomplete complaint mapping and missing request identifiers. They discussed batch closure and limitations in tracing individual requests to work. | DOT disputed implementation assessments, cited capacity constraints, and described individual Excel tracking introduced in July 2019. Auditors questioned supporting evidence for that change. This documents a historical traceability dispute in one workflow; it does not establish today's repair performance or show that another dashboard would resolve capacity constraints. |
| **A3 — [NYS Comptroller DCWP Local Law 144 enforcement audit, 2024-N-6](https://www.osc.ny.gov/files/state-agencies/audits/pdf/sga-2026-24n6.pdf)**; cover, scope p. 1, routing pp. 9–11, responses pp. 28–30 | Dated December 2025; audit period July 2023–June 2025; automated-employment-decision-tool complaints | In 12 test calls during August–September 2024, auditors reported nine were not connected to DCWP. Auditors also said inquiry records lacked sufficient transfer information. | DCWP disputed parts of the interpretation. Electronic submissions began in May 2025, and its response described July 2025 refresher training; auditors distinguished electronic intake from representative-handled calls. The small targeted test is not a citywide routing-failure estimate, and post-change effectiveness is unverified here. |

## Evidence that challenges a blanket visibility-gap claim

**W1 — [Official public-safety briefing transcript, August 18, 2023](https://www.nyc.gov/mayors-office/news/2023/08/transcript-mayor-adams-office-public-safety-holds-briefing-public-safety-new-york-city).** NYPD's technology chief described staff-facing apps showing pending requests and their age, and a clustering application. This is an attributed official account, not an independent effectiveness assessment. It contradicts an assumption that no staff-facing visibility tools exist anywhere in NYC, without establishing whether another agency has adequate tools today.

## Published workflow and where uncertainty enters

**W2 — [NYC311 Service Requests](https://portal.311.nyc.gov/article/?kanumber=KA-03116), reviewed 2026-12-16.** The page describes request submission, response-expectation information, agency-action notifications, and satisfaction offers after closure. It notes that a closed request can have an unresolved issue. The read-only article was reviewed; lookup functions and internal systems were not tested.

The following is a research synthesis, not a verified end-to-end workflow for every agency:

| Stage | Documented basis | Unknown or boundary |
| --- | --- | --- |
| Intake and destination selection | A3 examines representative-handled and electronic complaint pathways | A request that never reaches the right destination may be absent from the service-request extract; created records cannot measure all attempted submissions |
| Agency handling | A1 and A2 describe different agency systems, rules and recording practices; W1 describes existing operational tools | Historical accounts cannot be combined into one current operating procedure; queue ownership and permissions vary |
| Status and closure recording | W2 describes updates; A1 and A2 demonstrate why recorded status and action history need scrutiny | A closed timestamp does not independently establish a repaired condition, elapsed work time or satisfied requester |
| Feedback | W2 describes post-closure survey offers, excluding anonymous requests | Participation and public-data linkage remain unverified; survey responses need not represent all affected people |

## What the evidence supports versus what it does not

**Supported secondary-research conclusion:** routing assurance, record integrity and closure interpretation are credible problem areas to investigate because official sources document specific shortcomings or risks in bounded contexts.

**Not established:** a current visibility gap at our eventual agency; prevalence of present-day routing or closure errors; causal effects on delays; demand for ResolveAI; access to complete event histories; the ability to identify genuinely resolved cases from the public data; effectiveness of a new application or AI model.

**Unvalidated engineering hypothesis:** after selecting one agency and request type, a transparent evidence-based review of record completeness, timestamp consistency and closure descriptions may identify records requiring further interpretation. An unusual record is not proof of misconduct, incorrect closure, an unresolved condition or a missed SLA.

The original hypothesis concerns a yet-to-be-selected agency and remains unvalidated. W1 challenges only a broader claim that staff tools are absent everywhere; it neither confirms nor rejects the original agency-specific hypothesis. Consider data quality and closure interpretability as a candidate narrower problem, not a finalized scope change.

## Implications for ResolveAI

- Establish field meanings and dataset coverage before calculating duration or selecting targets. Do not equate administrative closure with resolution or use elapsed age alone to label a breach.
- Do not train a routing-failure predictor from recorded service requests as though they include all failed intake attempts. The service-request dataset is not assumed to contain only closed requests. An intake/inquiry source and verified destination outcomes would be needed, with permissions and linkage checked.
- Keep any future baseline descriptive and transparent: missingness summaries, timestamp checks and documented closure categories. Do not call such checks verified operational errors.
- No evidence here justifies a particular model, RAG corpus, autonomous action or external n8n notification. Any later automation needs validated users, rules and human review.
- Without stakeholder access, present ResolveAI as an independent public-data research prototype. Desk research can justify investigating a problem class; it cannot substitute for user acceptance or demonstrate business impact.

## Next manageable validation task

Select one audit-backed concern and map it to the public data: list the fields that would be needed, fields actually documented, missing evidence, and what a simple check could and could not conclude. Start with documentation only; do not download data or build models yet. If the required evidence is unavailable, narrow the question rather than inventing labels.

## Research status

Official-source findings documented; primary stakeholder validation unavailable; agency selection, current remediation checks, data feasibility and requirements approval pending. No agency communications or system changes were performed.
