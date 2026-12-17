# Pakistan adaptation: proposed Lahore waste-collection pilot

Research date: 2026-12-17. Status: recommendation for planning, not an approved city selection, operational partnership or validated business requirement. No application changes, official complaints, data downloads or external messages were made for this research.

## Recommendation in simple English

Start with **Lahore** and **uncollected household garbage**, corresponding to the published category **Non Collection of Waste**. Limit the first demonstration to one fictional service area. Do not combine missed collection, open-plot dumping, sewerage, road repairs and billing into one workflow.

Example: a fictional resident reports that ordinary household garbage has not been collected at a fictional street. Demo staff review the location, assign a fictional collection team and record progress. The resident tracks those updates. ResolveAI does not contact or dispatch a real collection service.

Why this scope: published local sources identify a waste service and complaint channel; the issue is easy to demonstrate with the existing form, staff queue and history. This is an engineering judgment about manageable scope, not evidence that Lahore needs a replacement complaint system or that this city has worse service than others. Service responsibility for a real address still needs confirmation, including private housing-society arrangements.

## Evidence and source limitations

| ID | What the source reports | Source | Access and limits |
| --- | --- | --- | --- |
| E-01 | Lahore's government helpline directory lists LWMC at 1139. | [Lahore government helplines](https://lahore.punjab.gov.pk/helplines) | Direct page opened. Confirms a published contact, not call availability or response quality. No call made. |
| E-02 | LWMC describes public complaint registration, escalation to field staff and recording resolution details. It also describes waste collection and arrangements with private/cooperative societies. | [LWMC company profile](https://www.lwmc.com.pk/public/index.php/company-profile) | Direct page opened. Mixes older contractor references and newer service descriptions; current operator, coverage boundaries and internal procedure are not independently verified. |
| E-03 | The published Suthra Punjab form lists Non Collection of Waste. It presents issue, location, contact and review stages; photo and GPS are described as optional. | [Government complaint form](https://suthra.punjab.gov.pk/complaint.php) | Search-index content only; direct opening failed. The PITB-hosted version also appeared in search. This is documentary evidence of the described interface, not a successful live form test. |
| E-04 | A published tracking page describes complaint ID plus the submitting mobile number for status/timeline access. | [PITB-hosted tracking page](https://suthra.pitb.gov.pk/track-complaint.php) | Search-index content only; direct opening failed. No tracking lookup or identity verification tested. A mobile number alone is not proof of phone ownership. |
| E-05 | A separate Suthra Punjab government page directs complaints toward email or helpline 1139. | [Suthra Punjab complaints](https://suthrapunjab.gop.pk/complaints) | Direct page opened. Different government pages describe different entry routes; their synchronization and backend relationship were not established. |
| E-06 | Published program material describes an app, location-based routing, field evidence and supervisory review. | [Suthra Punjab program overview](https://suthra.pitb.gov.pk/) | Search-index content only in this review. Describes intended process, not measured performance or access to internal tools. |

These are official-source descriptions, not independent audits. Indexed pages may be stale. No resolution deadline, exact staff role, API availability or escalation timetable was verified. Do not treat historical contractor names, promotional totals or government claims of effectiveness as current operational measurements.

## Existing process, as far as the evidence supports

1. **Report:** a person uses a published official complaint channel. The government directory and complaints page corroborate 1139 (E-01, E-05); indexed program pages also describe an app and web form (E-03, E-06).
2. **Record the issue and location:** the published web form describes category, description, district, tehsil/town, service location and contact details (E-03). The telephone script was not observed.
3. **Route:** LWMC describes forwarding complaints to field staff (E-02). Exact geographic rules and operator responsibility for a specific address remain unknown.
4. **Handle and record:** field handling and recorded resolution information are described (E-02, E-06). A recorded closure does not independently prove collection happened.
5. **Follow progress:** the indexed web tracking page describes complaint ID and mobile-number lookup (E-04). This research did not verify actual delivery of notifications or tracking reliability.

ResolveAI's Submitted → In review → In progress → Resolved labels are our demo design. They have not been confirmed as official Lahore status names.

## Assumptions to test and counterevidence

| Proposed assumption | How to test it | Evidence that would weaken it |
| --- | --- | --- |
| Residents need clearer complaint instructions. | Ask a small consenting convenience sample to explain the official instructions and the prototype. Record confusion without personal complaint details. | Residents already understand the official channels and prefer them. |
| Staff benefit from clearer assignment and history. | Seek an authorized staff conversation; otherwise keep this a simulation and record the access limitation. | Existing tools already supply adequate routing, history and supervision. |
| Urdu/English support improves usability for target users. | Let local readers compare a small set of reviewed labels and report comprehension problems. | Users need different language support or the proposed translations confuse them. |
| A software change can improve the selected problem. | Distinguish reporting/routing difficulties from collection capacity and service coverage. | The main constraint is trucks, staffing, schedules or coverage; another complaint screen adds no value. |

Existing registration, tracking and supervisory tools are counterevidence to any claim that these capabilities are absent. No interviews or measured improvements have occurred. Do not manufacture findings when stakeholder access is unavailable.

## Data feasibility

The bounded searches and pages reviewed did not establish a downloadable, licensed, complaint-level Lahore waste dataset or a supported integration API. This review cannot rule out an available dataset or API; availability and reuse permission remain open. Public forms and aggregate statements are not training datasets or permission to access private systems. No personal complaint records were collected.

Continue with explicitly synthetic Lahore-context examples in isolated demo storage. Keep the genuine NYC research dataset labeled NYC and unchanged; do not rename it Pakistani data or transfer its performance claims. Before using genuine local records, establish permission, usable fields, anonymization, retention and evaluation suitability. Do not scrape private complaints or add ML/RAG on assumed data.

## Next practical task: one-page pilot requirements

Prepare `docs/lahore-pilot-requirements.md` as a draft before editing the application:

| Item | Proposed first scope |
| --- | --- |
| City and service | Lahore; ordinary household waste not collected; recommendation pending owner adoption |
| Users | Fictional resident, demo dispatcher and demo collection team; real role names unverified |
| Intake | Description, fixed city, one fictional service area and optional fictional landmark; no CNIC, real phone, exact home location or photos needed for this exercise |
| Routing | Manual assignment to a clearly fictional Waste Collection Demo Team; no official dispatch |
| Progress | Existing demo statuses, required public notes and assignment history |
| Language | Draft Urdu/English labels for local-reader review, without changing the existing research dashboard |
| Outcome | Users can complete submission, assignment and tracking; record task completion and confusion without claiming cleaner streets or faster official service |

The current application does not yet have a waste-collection category, a Waste Collection Demo Team, structured city/area fields or a bilingual interface. These are proposed changes, not existing capabilities. Reuse the current workflow behavior while preserving existing saved demo complaints and keeping the NYC research view separate.

Use five clearly fictional scenarios: complete report, unclear location, repeat report, wrong service type and disputed resolution. Specify expected human handling for each; do not silently merge reports or add unapproved official workflow rules. Review this requirements draft before a small localization change. Then reuse the existing functional tests and add only checks needed for the agreed change.

Keep account verification, notifications, photo uploads, maps, official integration, public deployment and advanced AI for later requirements and evidence reviews. Existing localhost shared-key access remains a demo mechanism.

## Completion and open items

- Completed: bounded official-source desk research and this proposed scope/process map.
- Pending: owner adoption of the city/type, local-reader review, responsibility/coverage checks and pilot requirements.
- Unvalidated: demand for another tool, official workflow details, integration permission and genuine local data access.
- Review: checked source attribution, search-index limitations, proposed versus existing features, data feasibility and scope. The owner authorized a local commit after review; no push is authorized.
