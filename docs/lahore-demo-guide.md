# Lahore waste-collection demo

Implemented locally on 2026-12-17. This is an independent fictional demonstration; no complaint is sent to LWMC or any other authority. Urdu localization and the remaining pilot requirements are not delivered by this change.

## Try it

1. Open [Submit a complaint](http://127.0.0.1:8000/demo/submit) from the new home page.
2. Choose **Waste not collected (Lahore demo)**. The form shows fixed city **Lahore** and **Fictional Lahore Demo Area**. These are not verified service boundaries.
3. Enter a fictional title and description, plus an optional fictional landmark. Submit and save the private tracking number.
4. Open [Staff workspace](http://127.0.0.1:8000/demo/staff). To act as demo staff, retrieve your local staff key using the command below and load the queue. Enable **Unassigned only**. Never put the key in Git or share it.
5. Select the complaint, choose **Waste Collection Demo Team**, enter a public fictional reason and save. It leaves the Unassigned filter.
6. Clear the filter and reselect the complaint. Move through **In review → In progress → Resolved**, adding a public note and reselecting after each save.
7. Open [Track a complaint](http://127.0.0.1:8000/demo/track) and paste the same number to see Lahore, the fictional area, team and both histories. Lock staff when finished.

```powershell
docker compose exec -T resolveai cat /app/data/state/demo-staff-key.txt
```

For native Python, use that instance's ignored `data/state/demo-staff-key.txt`. Use the [existing workflow guide](demo-complaint-workflow.md) for storage and access limits.

## Behavior and compatibility

- The new API category is `Non Collection of Waste`; the resident-facing label is Waste not collected. Existing categories and team values are retained.
- The server derives and saves `city=Lahore` and `demo_area=Fictional Lahore Demo Area` for new complaints with this category. Client-supplied city/area values cannot override these fixed values.
- Other categories have no inferred city/area. Selecting them hides the Lahore form context. Earlier records are not renamed or treated as Lahore data.
- Startup adds nullable `city` and `demo_area` columns to the demo database. Existing tracking numbers, versions, status history and assignment history are retained; repeat startup is supported.
- Assignment remains manual and independent of status. The team is fictional; it is not a verified official department. Existing authorization, notes and shared-version checks apply.
- Demo storage remains separate from genuine NYC input and research metrics; raw data and staff keys remain excluded from Git.

## Verification

Subsequent scenario testing is tracked separately in [Lahore pilot acceptance results](lahore-pilot-acceptance-results.md), including the unclear-location test and its remaining limitations.

Twenty Python tests and eight Node regression tests passed, including a Lahore submission-to-resolution workflow, tracking after an app restart, fixed server metadata, filtered queue behavior and migration of an assigned generic complaint. JavaScript syntax and Git whitespace checks passed.

An isolated browser instance on localhost port 8001 used temporary storage and a synthetic staff key. The assistant submitted a fictional Lahore complaint, verified city/area in tracking and the staff queue, assigned the collection team, checked removal from Unassigned, saved all three status transitions, locked staff, reloaded and tracked using lowercase with surrounding spaces. Resolved status, location and both histories remained visible. Selecting Pothole hid Lahore fields. No browser console errors were returned. The temporary server was stopped afterward; user demo records and real staff keys were not used for this walkthrough.

This verifies the requested feature journey, not all five pilot acceptance scenarios, Urdu usability, official service quality or production readiness. The local Docker app was rebuilt for use on port 8000. Review also corrected tracking refresh after staff saves when the tracking field contains lowercase or copied spaces, with a regression check for both status and assignment. The owner authorized a local commit after review; no push is authorized.
