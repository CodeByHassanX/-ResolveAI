# Lahore pilot scenario results

Date: 2026-12-17. Technical testing by the development assistant; no resident/staff interview or owner usability acceptance is claimed. Requirements reference: [five fictional scenarios](lahore-pilot-requirements.md).

## Scenario status

| Scenario | Status | Evidence |
| --- | --- | --- |
| Complete report | Passed previously for the feature journey | [Lahore demo guide](lahore-demo-guide.md): submission, assignment, resolution, histories and reload |
| Unclear location | Passed on 2026-12-17 | Browser walkthrough and regression test below |
| Repeat report | Passed on 2026-12-17 | Isolated browser walkthrough and repeated-report regression below |
| Wrong service type | Passed on 2026-12-17 | Isolated browser walkthrough and wrong-service regression below |
| Disputed resolution | Passed on 2026-12-17 | Isolated browser walkthrough and reopening regression below |

All five listed fictional workflow scenarios have now been exercised technically. This does not complete the broader requirements: Urdu support, local-reader review and stakeholder validation are still pending.

## Unclear-location test

Used the current application on localhost port 8001 with temporary SQLite storage and a synthetic staff key. The usual app on port 8000, its saved demo complaints and its real key were not used for this walkthrough.

Test input: category Waste not collected, title **Fictional Lahore unclear location**, description **Demo only: garbage was not collected somewhere near the fictional market.** The optional landmark was left blank. No real address, personal details or official complaint was submitted.

| Step | Expected and observed result |
| --- | --- |
| Submit the incomplete report | Submission accepted; receipt and random private tracking number displayed; status Submitted, team Unassigned |
| Inspect the location | Tracking and staff queue showed Lahore, Fictional Lahore Demo Area and No fictional landmark provided |
| Load staff queue and enable Unassigned filter | The fictional report appeared in the filtered queue |
| Select report and save In review | Public note saved: The fictional location needs clarification before assignment. |
| Inspect queue and tracking again | Status In review, team Unassigned; report remained in Unassigned queue; clarification note visible |
| Check history | Submitted and In review status events retained; assignment history contained only the initial unassigned event; no resolution event added |
| Lock staff, reload and track with lowercase/copied spaces | Staff stayed locked; report and clarification note remained visible with status In review and team Unassigned |

The browser returned no console errors for the test tab. The temporary server was stopped after testing. Its tracking number and synthetic key are deliberately omitted from this document.

## Findings and practical limits

No application defect was found in this scenario, so no product-code change was needed. Added an automated regression test to preserve the behavior: an unclear-location report can remain unassigned in review, keep its note and histories, and survive reopening the application against the same database.

The optional landmark being blank is permitted by the requirements. A blank landmark does not always mean a description lacks a usable location. Staff must read the report; the app does not automatically judge location clarity or enforce a clarification hold. An authorized staff user could still assign a team or later mark it Resolved through allowed transitions. This test verifies the chosen manual handling, not automatic prevention of those actions.

There is no resident reply form, contact notification, location-edit feature or standalone note endpoint in this scenario. A tester and demo staff discuss clarification outside the app. No real collection occurred, and In review does not promise an official response or deadline.

## Earlier unclear-location verification

- Python suite: 21 tests passed, including the new unclear-location regression. Review strengthened explicit API-success checks, unassigned queue verification and preservation of the original submission history.
- Node browser-state suite: 8 tests passed.
- Git whitespace checks passed; genuine NYC source checksum remained unchanged.
- Only test and documentation changes were needed. Demo storage and staff keys remain outside Git. Reviewed for the owner-authorized local commit; no push is authorized.

## Repeated-complaint test — 2026-12-17

Used the redesigned interface on localhost port 8001 with temporary SQLite storage and a synthetic staff key. The normal app's saved demo records and real key were not used. Submitted the following identical fictional input twice through the submission page:

- Title: **Fictional repeated Lahore waste report**.
- Category: **Waste not collected (Lahore demo)**.
- Description: **Demo only: household waste remains at the same imaginary market entrance.**
- Landmark: **Imaginary market entrance**.

The temporary codes are referred to as A and B here; neither actual code nor the test key is included.

| Check | Observed result |
| --- | --- |
| Submit identical content twice | Two successful receipts with different tracking numbers; no silent merge |
| Review staff queue | Both reports appeared separately with identical descriptions and distinct codes |
| Assign Waste Collection Demo Team to A only | A gained a team/assignment event; B remained Unassigned |
| Move A to In review | A gained a status event with the note: Possible repeat report; this fictional complaint is reviewed separately. |
| Enable Unassigned only | Only B remained in that filtered queue |
| Lock staff and track A | In review, assigned team, two status events and two assignment events visible |
| Reload and track B using lowercase/copied spaces | Submitted, Unassigned, one initial status event and one initial unassigned event; no A updates |
| Check cross-record disclosure in displayed details | Neither report's tracking result contained the other's private code; notes did not copy it |

The browser returned no console errors. The temporary test server was stopped afterward. No real municipal complaint, duplicate notification or government action occurred.

### Findings and limits

No application defect was found; product code was unchanged. Added a regression test using identical payloads that compares the full second record before and after changes to the first, checks independent histories/versions, staff queue/filter membership, absence of cross-referenced private codes in these results, and persistence after reopening the application against the same database.

This confirms independent handling for the tested reports, not automatic duplicate detection, merging or guaranteed idempotent submission. Each successful POST creates a report, so an accidental resubmission can also create another record. Staff identification of a possible repeat is manual. The app does not redact another code if staff deliberately paste it into public notes; avoid doing that. Tracking remains bearer-code access rather than separate resident accounts: someone holding both codes can view both reports.

### Repeated-complaint verification

- Python suite: **23 tests passed**.
- Node browser-state suite: **12 tests passed**.
- Git whitespace and document-link checks passed; genuine NYC input checksum unchanged.
- Only tests, this results document and the progress tracker changed. Demo data and staff keys stay outside Git. Review strengthened explicit initial/final status, team, version, queue-count and original-history checks. Reviewed for the owner-authorized local commit; no push authorized.

## Wrong-complaint-type test — 2026-12-17

Used the redesigned screens on localhost port 8001 with temporary SQLite storage and a synthetic staff key. The normal app's saved complaints and real staff key were not used. No actual municipal complaint was submitted.

Submitted category **Waste not collected (Lahore demo)** with title **Fictional pothole in waste category**, landmark **Imaginary park entrance**, and description **Demo only: a pothole needs road repair near the imaginary park; this is not a missed waste collection.** The request intentionally conflicts with the selected category.

| Check | Expected and observed result |
| --- | --- |
| Submit the mismatched report | Accepted as Submitted and Unassigned, with a private tracking code; no automatic classification claim |
| Read the report in the staff workspace | Original pothole description and selected waste category remained available |
| Save In review with a public reason | Saved: This fictional report describes a pothole, outside the Lahore waste pilot. No official referral has been made. |
| Enable Unassigned only | The report remained visible as In review and Unassigned; no team-change event was added |
| Lock staff and track with lowercase/copied spaces | Resident tracking showed the mismatch explanation, In review status and Unassigned team |
| Reload and look up the report again | Note and both histories persisted: Submitted/In review status events and only the initial unassigned event |

No browser console errors were returned. The temporary server was stopped after testing; its key and tracking code are omitted here.

### Findings and limits

No application defect was found in the specified manual workflow; product code was unchanged. Added a regression test covering submission, manual review, Unassigned queue membership, original category/text preservation, absence of new assignment events and persistence when reopening the application against the same database. The automated test also checks that no genuine-data directory is created in its temporary fixture.

The app does not detect this mismatch, change the selected category or route the complaint to a road-repair service. Staff interpret the text and record a public explanation. There is no wrong-service status, category-edit action, referral integration or forced hold. Staff could still choose an allowed assignment/status later; this test does not claim automatic prevention. The generic Pothole demo category remains available separately and is not a verified Lahore road service.

### Wrong-service verification

- Python suite: **24 tests passed**.
- Node browser-state suite: **12 tests passed**.
- Document links and Git whitespace checks passed; genuine NYC source checksum unchanged.
- Only tests, this results document and the progress tracker changed. Demo data and staff keys remain outside Git. Review confirmed the test checks manual handling, preserved input and histories, queue membership and persistence, without claiming automatic classification. Reviewed for the owner-authorized local commit; no push authorized.

## Disputed-resolution test — 2026-12-17

Used the redesigned screens on localhost port 8001, temporary SQLite storage and a synthetic staff key. The normal application's saved demo complaints and real key were not used. Submitted **Fictional Lahore disputed resolution** in the waste category with a fictional park landmark. No real repair, collection or government action occurred.

The dispute was an explicit tester/staff discussion outside the app: the tester reports that the fictional waste remains despite the recorded resolution. There is no resident dispute-submission button or notification flow in this test.

| Check | Expected and observed result |
| --- | --- |
| Create and assign | New report starts Submitted; demo staff assign Waste Collection Demo Team with a reason |
| Progress through In review, In progress and Resolved | Each allowed transition saves its own public note; the report has four status events and two assignment events |
| Select the resolved complaint | Staff are offered In review as the next status |
| Reopen with an explanation | Saved note: Reopened for review: the tester reports that the fictional waste remains after the recorded resolution. |
| Compare staff progress history | The earlier four status entries remain in order; a fifth In review entry is appended, including the earlier Resolved statement |
| Compare assignment history | Both assignment events are unchanged; Waste Collection Demo Team stays assigned |
| Lock staff, track using lowercase/copied spaces, then reload and track again | Current status In review; all five status entries, both assignment entries, tracking number and Lahore details remain visible |

The browser text before/after comparison confirmed that the earlier progress history was retained and the assignment history stayed unchanged. No browser console errors were returned. The temporary server was stopped afterward; its private code and synthetic key are omitted from this document.

### Findings and limits

No product defect was found, so application code was unchanged. Added a regression test covering the full assigned Lahore lifecycle, rejected reopening attempts and successful reopening. Unauthorized requests return 403, blank notes 422, stale versions 409, and Resolved → In progress 409. These negative cases were checked through automated API tests, not browser manipulation. The test compares the entire record before/after rejected attempts, verifies the existing status history as an exact prefix after reopening, retains the full assignment history and original complaint fields, and verifies persistence by reopening the app against the same database.

A valid reopen changes status from Resolved to In review, increments the complaint version and appends a reason; it does not delete a closure statement, create a new complaint or silently unassign the team. The browser and regression test exercise staff action, not proof that a resident's statement is correct or an automated dispute decision. Resident requests for another review would be a separate feature with its own requirements.

### Current verification and next task

- Python suite: **25 tests passed**.
- Node browser-state suite: **12 tests passed**.
- Document links and Git whitespace checks passed; genuine NYC source checksum unchanged.
- Only tests, this results document and the progress tracker changed. Demo data and staff keys remain outside Git. Review confirmed the automated rejection checks, exact prior-history preservation and persistence assertions match the documented manual workflow. Reviewed for the owner-authorized local commit; no push authorized.

All five fictional workflow scenarios have technical evidence. Next, review these results and decide the scope of a small resident review-request feature before implementing it. A possible draft would let the holder of a resolved complaint's private tracking code explain that the problem remains, put the request in the staff queue and require staff review before reopening. This is a proposal, not an implemented or validated requirement. Urdu support and owner/local-reader usability review also remain open.
