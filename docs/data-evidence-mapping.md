# NYC 311 data-evidence mapping

Review date: 2026-12-16. Dataset ID: `erm2-nwe9` (311 Service Requests from 2020 to Present).

**Status:** documentation review only. No request records have been downloaded or profiled. Field availability in metadata does not establish completeness, accuracy or fitness for a selected agency. No stakeholders have been interviewed and no model or operational workflow is approved.

Follow-up: a later [first sample inspection](first-data-inspection.md) retrieved 20 genuine DOT pothole records. The status above describes this mapping's original metadata-only review; sample observations are recorded separately.

## Sources and method

- **S1 — [Official dataset metadata JSON](https://data.cityofnewyork.us/api/views/erm2-nwe9.json):** retrieved and inspected, including the column list. Exact display labels below come from `name`; API identifiers come from `fieldName`. These serve different purposes; use API identifiers in future queries.
- **S2 — [Official dataset landing page](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9):** navigation link. The web tool returned a minimal page, so field verification relies on S1 rather than a rendered table.
- **S3 — [Official dataset-change notice](https://www.nyc.gov/opendata/news/all-news/311-Service-Requests-Updates):** reviewed; renamed category labels do not change the API names.

S1 lists a spreadsheet dictionary attachment, but its workbook was not retrieved or reviewed. This is a focused mapping of relevant fields, not a complete data dictionary. Official descriptions are summarized; the limitations column is our engineering interpretation, not a statement made by NYC.

## Field evidence and limits

All exact field labels, identifiers and summarized meanings in this table are verified against [S1](https://data.cityofnewyork.us/api/views/erm2-nwe9.json).

| Information needed | Exact display label | Exact API identifier | Documented meaning (summary) | Interpretation: what this cannot establish |
| --- | --- | --- | --- | --- |
| Request identity | Unique Key | `unique_key` | Request identifier | Does not identify a unique real-world incident; separate reports may concern the same condition. Check uniqueness in any extract. |
| Request creation | Created Date | `created_date` | Creation timestamp | Does not establish when the underlying condition began or active work started. |
| Recorded closure | Closed Date | `closed_date` | Agency closure timestamp | Does not prove repair, satisfactory resolution or complete handling history. |
| Agency abbreviation | Agency | `agency` | Responding agency acronym | Does not identify individual staff, assignment history or whether the destination was correct. |
| Agency name | Agency Name | `agency_name` | Responding agency name | Does not establish team ownership or operational permissions. |
| Request state | Status | `status` | Recorded request status | Does not supply the full event sequence or independently confirm outcomes. |
| Latest action text | Resolution Description | `resolution_description` | Last agency action; may include future steps | Not a verified outcome label or necessarily a resident's complaint narrative. |
| Latest agency update | Resolution Action Updated Date | `resolution_action_updated_date` | Last agency update timestamp | Not necessarily closure, repair or the first response. |
| Expected update | Due Date | `due_date` | Expected update date based on category and internal SLAs | Not automatically a repair deadline or sufficient evidence of an SLA breach. |
| Broad category | Problem (formerly Complaint Type) | `complaint_type` | Agency-defined topic category | Not a verified urgency label or evidence that routing was correct. |
| Category detail | Problem Detail (formerly Descriptor) | `descriptor` | Further category detail, not always required | Missingness may be legitimate; not automatically erroneous data. |
| Independent confirmation of a fix | Not established | No dedicated field identified in the reviewed schema | None established | Requires a separately verified outcome source and valid linkage; do not invent a resolved-successfully label. |

The reviewed metadata declares the four date fields above as `calendar_date`, and the other named fields as `text`. Parsing, timezone and daylight-saving treatment still require verification; do not silently assume UTC. Category labels can change while API names remain stable [S3](https://www.nyc.gov/opendata/news/all-news/311-Service-Requests-Updates).

## Research question and provisional answer

**Question:** can we measure recorded time to closure, and does that prove the reported problem was fixed?

**Documentation-supported feasibility:** creation and closure fields are documented, so a recorded interval is possible in principle.

**Proposed calculation, not yet run:** `closed_date - created_date`, after checking timestamps and determining which records represent a valid recorded closure. Call the result **recorded time to closure**, not resolution time or staff working time.

**Evidence boundary:** a computed interval would describe two recorded events. It would not independently prove a fixed condition, timely service, resident satisfaction or a causal explanation for delay. See [the oversight findings](official-oversight-and-workflow-findings.md) for bounded historical reasons to investigate recording semantics.

## Proposed validation checks — not findings

Before calculating or comparing intervals:

1. Select a bounded period, one agency and a coherent request category; document extraction time and selection rules.
2. Inspect actual timestamp formats and missing values. Establish timezone handling and the chosen elapsed-time convention.
3. Check duplicate identifiers, closure-before-creation values, creation or closure timestamps after the extraction time, and status/date disagreements. Future due dates may be expected and are not automatically anomalies. Investigate exceptions before calling them errors; never silently correct or discard them.
4. Define eligibility for the closure calculation using observed status values, dates and agency-specific evidence. Report all excluded or unclassifiable records and reasons.
5. Keep requests without an established closure separate. A missing closure date alone does not prove a request is open. If reporting open-request age, first validate open-state semantics and use an explicit as-of time.
6. Report coverage alongside any closed-request statistics. Those statistics are conditional on the observed closed subset; they do not describe the eventual duration of all submitted requests.
7. Do not use the latest resolution text or closure information as if it were available at intake in a future prediction model. The reviewed schema alone does not establish point-in-time histories or reopen sequences.

## Unvalidated assumptions and missing evidence

- Sufficient usable records exist for the eventual agency/category: untested.
- Agency recording practices and categories are comparable across periods: untested.
- Text descriptions can distinguish fixed from unfixed conditions reliably: untested; no independently verified labels exist in this project.
- A due-date comparison measures the desired obligation: untested; validate the update event, applicable rule, exceptions and relevant history first.
- Public fields can reproduce the audit findings: untested; audits may rely on internal records absent from this dataset.
- Staff need a new tool or would benefit from one: unvalidated; schema inspection cannot establish user demand or business impact.

## Next manageable task

Review this mapping and choose a descriptive question whose required fields are documented, such as how recorded closure intervals vary within one agency/category. Define its limitations before proposing a small sample extraction. Agency selection, sample collection and implementation remain pending; no current operational failure is established by this document.
