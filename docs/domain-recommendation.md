# Domain recommendation: municipal service-request management

Research date: 2026-12-16. Status: the project owner selected municipal service-request management using NYC 311. Stakeholder needs, agency-specific scope and dataset suitability remain unvalidated. No data has been downloaded or profiled, and no models are authorized. See [the stakeholder interview plan](stakeholder-interview-plan.md) for the next validation step.

## Recommendation and reasoning

The selected domain is municipal non-emergency service requests, with NYC 311 as the initial genuine data source to assess. Begin with one agency and a bounded period, selected after inspecting field coverage and category volumes. This is a public-data portfolio prototype, not a system endorsed by or deployed for NYC.

This is an engineering judgment based on the documented availability of operational categories, agencies and creation/closure timestamps. These make it possible to investigate workflow and closure-time questions without assuming rich complaint narratives exist. A locally accessible organization could become a better choice if it supplies credible stakeholder evidence and authorized usable data.

## Evidence and alternatives

| Candidate | Verified evidence | Fit and unresolved limitations |
| --- | --- | --- |
| NYC 311 | Official dataset documents agency-directed requests, problem categories, agency, location and creation/closure dates [S1]; official update documents renamed category labels [S2] | Leading candidate for workflow analytics and possible closure-time analysis; inspect raw schema and samples before committing to targets or NLP |
| CFPB financial complaints | Official sources offer freely usable downloads and API access [S3]; field reference includes product, issue, company, received/sent dates, response category and timely-response flag [S4] | Strong alternative for structured complaint analytics; reviewed field reference does not list narrative text or a final resolution timestamp, so text classification and resolution-duration prediction are not established |
| Local organization | No organization, stakeholder interview or authorized dataset identified | Potentially strongest business validation, but current access and feasibility are unknown |

## Genuine dataset shortlist

1. **Primary candidate:** NYC 311 Service Requests from 2020 to Present [S1], dataset ID `erm2-nwe9`. The official catalog describes daily updates and no customer-identifying information. Check geographic-detail privacy and current terms before export or publication. The initial API sample retrieval failed; row-level availability and quality remain unverified.
2. **Historical option:** NYC 311 Service Requests from 2010 to 2019 [S5]. Treat it as an optional historical dataset, not an independent validation population. Schema compatibility and time-related changes need checking.
3. **Alternative domain:** CFPB Consumer Complaint Database [S3]. Use the official source rather than an unattributed mirror. Do not assume older tutorials describe the current schema. The documentation says records are not representative of all consumer experiences and advises accounting for company size when comparing complaint volume.

Official NYC changes rename Complaint Type to Problem and Descriptor to Problem Detail while preserving API names [S2]. Imports should use verified API identifiers rather than assuming display labels are stable.

## Five-sentence problem hypothesis

1. Municipal service-request coordinators and agency supervisors are the proposed users of ResolveAI, but these stakeholder roles and their needs have not yet been validated through interviews.
2. We hypothesize that they may find it difficult to identify aging requests and recurring problem categories efficiently within their existing processes.
3. If that difficulty exists, residents may experience longer waits and staff may spend additional time reviewing queues, but neither impact has been measured for this project.
4. We would test the hypothesis using official request records to describe closure-time patterns and open-request age, alongside stakeholder interviews or workflow observations to establish whether visibility is actually inadequate and why.
5. A simple dashboard with filters, transparent age-based review flags and human-reviewed queue summaries is the proposed non-AI baseline, whose usefulness must be evaluated before introducing prediction or language models.

## Boundaries and unvalidated assumptions

- Staff need additional queue visibility: unvalidated; existing tools may already solve this.
- Age-based flags help review: unvalidated; age is not a measure of urgency, harm or contractual lateness.
- Closed date indicates satisfactory resolution: unvalidated; administrative closure is not proof of resident satisfaction.
- A usable predictive target and sufficient historical examples exist: unvalidated pending data profiling and target definition.
- Suitable free-text inputs, sentiment labels, duplicate labels and approved knowledge sources exist: unvalidated. Do not infer that structured category text is a citizen narrative.
- NYC findings transfer to Pakistan or another municipality: unvalidated. A different operating context needs fresh stakeholder and requirements work.
- n8n queue summaries could help: candidate workflow only, with controlled demo destinations and human review; no real agency communications are authorized.

## Feasibility and evaluation gates

Before approving implementation scope, review dataset terms and dictionary, retrieve a small local sample, check dates/missingness/category coverage, and identify stakeholder evidence or explicitly disclose its absence. Separate timestamp-derived closed-request duration from the age of still-open requests; ignoring open cases can bias estimates. A model must use only information available at prediction time, not later closure or resolution fields. Use chronological evaluation and investigate repeated requests before choosing splits.

Baseline candidates: category counts, median observed closure time, open-request age and a review queue. These describe records, not causes. Possible later ML: closure-time estimation only after target validation. RAG requires a separate authoritative knowledge collection. No evidence currently justifies deep learning or agents.

Proposed business measures require validation: staff review time, missed review cases and usefulness of queue summaries. Historical open data alone cannot demonstrate reduced handling effort or improved resident satisfaction.

## Sources reviewed

The NYC schema-change page [S2] and CFPB field reference [S4] were rechecked during the document review on 2026-12-16. Documentation establishes published descriptions, not the quality or full contents of an actual data extract. In particular, absence of a narrative field from the reviewed CFPB reference is not proof that no narrative data exists in any release.

- [S1: NYC 311 current dataset](https://data.cityofnewyork.us/Social-Services/311-Service-Requests/erm2-nwe9) — genuine dataset catalog and field descriptions; reviewed via search-indexed official content.
- [S2: NYC dataset changes](https://www.nyc.gov/opendata/news/all-news/311-Service-Requests-Updates) — official schema-label changes and historical split.
- [S3: CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) — access, reuse statement and interpretation cautions.
- [S4: CFPB field reference](https://cfpb.github.io/api/ccdb/fields.html) — current documented fields.
- [S5: NYC 311 historical dataset](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-2019/76ig-c548) — genuine historical option; source identified, not profiled.
- [S6: CFPB complaint process](https://www.consumerfinance.gov/complaint/process/) — submission, routing, company response and consumer review stages; a company response is not synonymous with satisfactory resolution.

## Next manageable task

Review the stakeholder interview plan and test the unmet-need hypothesis. Domain selection is complete; a specific agency, justified product scope and dataset suitability still require evidence.
