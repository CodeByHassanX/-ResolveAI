# Problem still exists

**Implemented in the local Lahore demo · 2026-12-17**

A tracking number holder can ask staff to review a resolution. Only staff can reopen a complaint. These rules describe the independent prototype. Their suitability for real municipal work remains unvalidated.

## Try both roles

1. Follow the [Lahore demo](lahore-demo-guide.md) through **Resolved**. Keep the staff workspace in a separate tab.
2. In [Track a complaint](http://127.0.0.1:8000/demo/track), check the original number. Expand **Problem still exists**, describe the issue using fictional details and select **Request staff review**.
3. Check for **Pending review**. The complaint stays **Resolved**. If the connection drops, retry the same explanation or check status again.
4. In the [staff workspace](http://127.0.0.1:8000/demo/staff), enable **Pending review requests**. If already enabled, toggle it off and back on to refresh. Select the report and read the original resolution and resident explanation.
5. Choose **Reopen for review** or **Keep resolved**, add a public explanation and select **Save review decision**. Lock the workspace.
6. Check the same number again. Compare the current status with **Review request history**. Try the other outcome on a second fictional report.

## Storage and API

- `POST /api/demo/review-requests` accepts the tracking number, resolution ID, expected version, note and retry token. The response contains the refreshed complaint without the retry token.
- `GET /api/demo/staff/complaints?pending_only=true` filters the staff queue. `pending_count` always covers the whole queue.
- `POST /api/demo/staff/review-decision` requires the staff key, tracking number, resolution ID, expected version, outcome and public note. Both writes use the existing session and origin checks.
- The demo database stores one submission in `review_requests` and at most one staff response in `review_decisions` per resolution. Both use the original status event ID. The [architecture](architecture.md) describes the separate NYC research store.

## 1. Resident request rules

| ID | Rule |
| --- | --- |
| R-01 | On tracking, show **Problem still exists** only for a Resolved complaint explicitly recorded as the Lahore waste pilot: category Non Collection of Waste, city Lahore, area Fictional Lahore Demo Area. Generic/legacy complaints are not inferred to be Lahore complaints. If a request already exists for the latest resolution, show that request/outcome instead of another submission form. Enforce eligibility on the server too. |
| R-02 | Require an explanation of 20–1,000 characters after trimming. Use fictional details only; no new name, phone, CNIC, photo, location or account fields. |
| R-03 | Before submission, explain: this asks demo staff to review the recorded resolution; it does not automatically reopen the complaint or contact an authority. |
| R-04 | A successful submission creates a linked **Pending review** request. The complaint remains Resolved, its team is unchanged, and its existing status/assignment histories are unchanged. |
| R-05 | Show a saved confirmation, the explanation, submission time and Pending review state on tracking. The resident returns with the same tracking number; no additional private code is required. |
| R-06 | Allow one request per recorded resolution event, including after a decision not to reopen. A later staff reopening and new resolution create a new opportunity to request review. Ordinary assignment/version changes do not create another opportunity. |
| R-07 | Disable the submit button while saving. Repeated delivery of the same logical submission must return its existing result without another request/event. Identify a logical submission with a random retry token generated before saving and reused on retries, including after an uncertain network result. Bind it to the complaint, resolution event and submitted explanation; reuse with changed content must conflict. An identical retry returns the existing request with its current outcome and does not increment versions again. Keep the token in page memory, never in URLs; after reload, tracking shows any existing request. A different submission for the same resolution must be rejected with a clear “A request already exists for this resolution” message and no mutation. |

“Resident” means someone holding the tracking code, not a verified individual or the proven original author. Anyone with that code could submit/read the request under this demo design. Do not imply identity verification or broaden public access to complaint lists.

## 2. Staff review rules

The staff dashboard should show the number of pending requests and a **Pending review requests** filter. This filter is separate from **Unassigned only**; pending requests must remain discoverable even when a team is already assigned. Turning on Pending review requests initially clears Unassigned only so assigned requests are visible. If the user then enables both, combine them with AND and label that combination clearly. The pending badge counts all pending requests; the queue total and pagination reflect the active filters. Show an explicit empty state when no requests match.

Selecting a request shows the original complaint, its latest recorded resolution, resident explanation/time, assigned team, and full status/assignment/request histories. Staff use the existing local demo staff key; a public tracking/session token alone cannot authorize a decision.

| Decision | Request outcome | Complaint outcome |
| --- | --- | --- |
| **Reopen for review** | Pending review → Reopened; save staff explanation and decision time | Resolved → In review; append the same explanation as a new status event; retain assigned team |
| **Keep resolved** | Pending review → Not reopened; save staff explanation and decision time | Remains Resolved; no extra or rewritten status/assignment event |

Decisions apply only to a Pending review request linked to the complaint's latest resolution event while the complaint is still Resolved. Reject an outdated or terminal request without changing it. Both decisions require a public explanation of 5–500 characters after trimming. Suggested plain wording: “Reopened to check the reported remaining waste” or “Kept resolved because [specific demo reason].” Do not treat the example reason as evidence that collection happened.

Request outcomes are separate from complaint statuses. Do not add Pending review or Not reopened to the existing complaint status list. Keep the existing status and team values compatible.

## 3. History and consistency rules

- Keep each request linked to its complaint and the exact resolution status event it disputes. Identify this cycle by the resolution event, not the shared complaint version: an assignment change must not permit another request about the same closure.
- Preserve the original complaint text, private tracking number, previous status events (including Resolved), assignment events and resident explanation. Requests and decisions are additional records; no editing/deleting old history through this workflow.
- Present review-request history as a separate labeled section alongside existing histories. Show Pending review and the eventual outcome, UTC-backed timestamps displayed with clear local-time labeling, and the public staff reason. Keep the submitted event and decision event in request history, with a separate current-outcome value if needed; the current value must not erase earlier events. Do not imply a new Submitted event occurred.
- Submitting a request or deciding it must use the current complaint version and increment it once on success. Stale submissions/decisions must ask the user to refresh and cause no partial changes. A retried already-completed logical submission remains idempotent under R-07.
- Check eligibility, per-resolution uniqueness and version inside the same database transaction as the write. For reopening, the request outcome, complaint status/version and appended status event must succeed together or all roll back.
- Concurrent staff decisions: only one wins. A stale or already-decided request cannot append a second decision/status event. Do not overwrite the first staff decision.
- Preserve existing manual staff reopening. If staff use the ordinary Resolved → In review action while a request is pending for that resolution, record that pending request as Reopened in the same transaction, using the staff's reopening note. Do not leave an already-reopened complaint waiting for a second reopen decision.
- Assignment changes remain available and do not decide a request. They retain existing version protection. A pending reviewer must refresh after another staff update.
- Existing records migrate without invented review requests or past disputes. Save new data only in the ignored demo database; genuine NYC records and research metrics remain separate.

This is an application history, not a tamper-proof audit against someone with direct local database access. The shared staff key identifies a demo staff action, not an individual employee.

## 4. Tracking, privacy and boundaries

Explain the request outcome in plain English on tracking: **Pending review — the complaint is still marked Resolved**, **Reopened — staff are reviewing it again**, or **Not reopened — read the staff explanation**. Retain older requests when later resolution cycles occur, and attach each to its own closure event. For older requests, describe outcomes as past decisions (for example, Reopened at the decision time), and display the complaint's current status separately; a historical Reopened outcome must not imply that a subsequently resolved complaint is still under review.

Reasons are visible to holders of that complaint's tracking number. Render them as plain text; do not place codes or staff keys in URLs, browser storage, public notes or logs added for this feature. Keep session/same-origin checks on writes and staff-key checks on decisions. A staff lock or late response must not restore private queue/detail content.

No email/SMS, file upload, automated truth assessment, AI classification, dispatch, promised resolution deadline, resident reply thread, withdrawal, appeal-on-the-same-resolution or public deployment is included. Review requests do not prove the reported problem exists. Identity, abuse prevention and real-data/privacy requirements would need separate work before any real-user service.

## 5. Acceptance checks

| ID | Test and expected result |
| --- | --- |
| A-01 | Eligible resolved Lahore complaint: valid request saves once, stays Resolved/assigned, shows Pending review; earlier histories remain exact. |
| A-02 | Unknown code, non-Resolved or generic complaint, blank/short/oversize explanation: reject without creating a request or changing complaint history. |
| A-03 | Retry identical logical submission and submit a second request for the same resolution: one request/event only; clear existing-result/conflict feedback; changed content under an existing retry token conflicts; no extra version increment on an identical retry. |
| A-04 | Staff reopen: exactly one new In review status event and decision; original Resolved event, text and assignment history retained. |
| A-05 | Staff keep resolved: decision/reason visible, status still Resolved, no added status/assignment event; same-resolution resubmission remains unavailable. |
| A-06 | Public/session-only or wrong staff key, blank staff reason, stale version and competing decisions: rejected; no partial writes or misleading history. |
| A-07 | Ordinary staff reopen with pending request: one reopen event and the request marked Reopened atomically, without a second decision. |
| A-08 | Assignment changes and later resolution: assignments do not reset request eligibility; a genuinely later resolution event allows a new request without altering the previous one. |
| A-09 | Reload/app restart, pending filter/counts, mobile/keyboard navigation and staff locking: data retained, combined-filter semantics and historical/current labels correct, controls/states understandable; private codes stay out of URLs. |
| A-10 | Existing demo lifecycle and genuine NYC summaries/checksum remain unchanged except for the explicitly requested demo actions; no keys/data enter Git. |

## Error handling

- After an uncertain connection failure, retry the same explanation. If the server confirms a conflict, check status again to see the saved request or latest complaint version.
- A saved staff decision remains confirmed if the queue fails to refresh. Reload the queue before acting again. A delayed save does not clear a different complaint selected in the meantime.
- New review explanations, status notes and assignment reasons reject complete demo tracking numbers and the current staff key. This check cannot detect every sensitive detail. Use fictional information only and keep secrets out of all fields.

## Verification results

The reviewed suite passed 33 Python tests and 18 JavaScript tests. These totals cover the full prototype.

- **API and storage.** [Python tests](../backend/tests/test_demo.py) cover eligibility, retries after decisions, new resolution cycles, stale writes, simultaneous decisions, rollback on a simulated database failure, filtering and persistence.
- **Interface.** [JavaScript tests](../frontend/tests/workflows.test.js) cover lost responses, disabled submission, historical labels, filter behavior, locking, late decisions and failed queue refreshes.
- **Browser walkthrough.** Two fictional assigned reports started Resolved in temporary storage. Both requests remained Resolved while pending. Staff reopened one and kept the other resolved. The global count fell from two to one to zero. The combined filter produced an empty queue while both reports were assigned. Both decisions and earlier histories appeared after reload. Keyboard activation and a 320-pixel viewport were checked. This was a technical walkthrough, not a formal accessibility audit or resident usability study.

## Decisions for review

- Should a resident be able to request review more than once for the same resolution?
- What information would make a **Keep resolved** explanation useful to a resident?
- If staff reopen the report directly, will the linked decision and history be clear to both roles?

Use these questions for local-reader feedback before extending the pilot.

---

[Documentation index](README.md) · [Project overview](../README.md)
