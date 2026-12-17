# Lahore pilot scenario results

Date: 2026-12-17. Technical testing by the development assistant; no resident/staff interview or owner usability acceptance is claimed. Requirements reference: [five fictional scenarios](lahore-pilot-requirements.md).

## Scenario status

| Scenario | Status | Evidence |
| --- | --- | --- |
| Complete report | Passed previously for the feature journey | [Lahore demo guide](lahore-demo-guide.md): submission, assignment, resolution, histories and reload |
| Unclear location | Passed on 2026-12-17 | Browser walkthrough and regression test below |
| Repeat report | Not yet exercised as a pilot acceptance scenario | Pending |
| Wrong service type | Not yet exercised as a pilot acceptance scenario | Pending |
| Disputed resolution | Not yet exercised as a pilot acceptance scenario | Pending |

These results do not complete the broader requirements: Urdu support, local-reader review, remaining scenarios and stakeholder validation are still pending.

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

## Verification and next task

- Python suite: 21 tests passed, including the new unclear-location regression. Review strengthened explicit API-success checks, unassigned queue verification and preservation of the original submission history.
- Node browser-state suite: 8 tests passed.
- Git whitespace checks passed; genuine NYC source checksum remained unchanged.
- Only test and documentation changes were needed. Demo storage and staff keys remain outside Git. Reviewed for the owner-authorized local commit; no push is authorized.

Next practical task: test two fictional reports of the same issue. Verify that they keep separate private tracking numbers and histories, and that staff do not imply automatic merging or expose one report's tracking code in another report's public notes.
