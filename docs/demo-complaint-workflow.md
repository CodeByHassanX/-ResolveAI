# Local demo complaint submission and tracking

This feature is a local demonstration. It never submits to NYC, changes genuine NYC311 records or claims a municipality will act. Use fictional details only; no emergencies, contact details or exact home addresses. Demo complaint text and status notes are not AI-generated municipal findings.

## Submit and track

1. Open [Submit a complaint](http://127.0.0.1:8000/demo/submit). The [home page](http://127.0.0.1:8000/) links to submission, tracking and staff screens.
2. Enter a title, category, description and optional approximate fictional location.
3. Submit. The initial status is Submitted. Save the random DEMO-prefixed tracking number.
4. Open [Track a complaint](http://127.0.0.1:8000/demo/track) and enter that number to see status and the full public status history.

The tracking number contains 96 random bits and acts as a private access code. Anyone holding it can view the complaint and its updates. Tracking uses a POST body so the number is not placed in URLs or ordinary request-path logs. There is no public list or account-based recovery; staff can locate records through their protected local queue. Do not share the number or put sensitive data in complaints. There is no file upload or email integration.

## Request a resolution review

For a resolved Lahore waste complaint, expand [Problem still exists](problem-still-exists-requirements.md) on the tracking page. Staff can reopen it or keep it resolved. Both outcomes preserve the original history. If a decision is confirmed but the queue fails to refresh, reload the queue before taking further action.

## Staff updates

Staff access uses a separate random local demo key, never returned by the public session endpoint. For the running Docker app, retrieve it yourself in the project terminal:

```powershell
docker compose exec -T resolveai cat /app/data/state/demo-staff-key.txt
```

Open [Staff workspace](http://127.0.0.1:8000/demo/staff) and paste it into Local demo staff key, then select Load staff queue. The key stays in page memory and is not saved in browser storage, URLs or source code. Use Lock workspace when finished. This is shared-key protection for a localhost demo, not production identity or role management.

Select a complaint, choose an allowed next status, add a short public note, and save. All status notes are visible through the tracking code. The usual progression is Submitted → In review → In progress → Resolved. In review can resolve directly; In progress can return to review; Resolved can reopen to review. Invalid transitions are rejected. Each update checks the version loaded by the staff page; stale updates return a conflict rather than overwrite someone else's work. Status and history are saved in one database transaction.

For a native Python run, the staff key is in data/state/demo-staff-key.txt. Native and Docker runs use separate local state unless explicitly configured otherwise; use the key for the instance you are accessing. The optional RESOLVEAI_DEMO_STAFF_KEY environment variable can supply the key before startup. Do not commit a key or insert it into compose.yaml. Restart after deliberately changing the configured key; replacing a key does not modify complaint records.

## Complaint overview

Open the [staff workspace](http://127.0.0.1:8000/demo/staff) and load the queue with the local staff key. The overview covers every local demo category. Choose **Trends and workload** to collapse or expand the charts. Use **Lock workspace** to clear the overview and private queue.

- **Open complaints** includes Submitted, In review and In progress. Open plus Resolved equals Total complaints.
- **Awaiting staff review** counts pending resident review requests on resolved complaints. This overlaps Resolved. Reopening moves the complaint back to Open.
- **New complaints** counts submissions on the current UTC day and the previous six UTC days. Today is incomplete. Reassignment and reopening do not count as new submissions.
- **Open complaints by team** counts open reports under the current team, including Unassigned. Each chart scales its bars to its own highest count.

The staff queue API calculates the overview and list in the same database read. Filtering or paging changes only the list. Loading the queue again refreshes the counts. There is no background polling. These figures describe fictional reports and cannot measure municipal service quality.

## Demo team assignment

New demo complaints start Unassigned. Staff can choose Road Maintenance, Street Lighting, General Services or Waste Collection Demo Team, reassign to another demo team, or choose Unassigned to release responsibility. These are fictional demonstration teams, not verified NYC departments or automated routing recommendations. Assignment does not send messages or dispatch anyone.

In the staff workspace, enable Unassigned only to filter the queue. The displayed total and pagination apply to that filter. Select a complaint, choose Assign demo team, enter a public assignment reason, then select Save assignment. Reselect the refreshed row before making another assignment or status update. Current team and the timestamped assignment history are also visible through the complaint's tracking number. Reasons are public to holders of that number; do not include private internal notes.

Assignments and status updates share the complaint version counter. Both require the local staff key, session token and permitted browser origin. Stale versions, unsupported team names, blank reasons and repeated identical assignments are rejected without appending misleading history. Team changes and history entries commit atomically. Changing the team does not change the status; this local demo does not require assignment before a status transition.

The existing demo database migrates by adding a nullable assigned_team column and an assignments table. Existing records and status history are retained. Legacy complaints are shown as Unassigned with no historical assignment changes recorded; no past assignment events are invented. New submissions receive an initial Unassigned history event. Nothing is added to genuine NYC files, research metrics or the n8n research queue.

POST /api/demo/staff/assignment accepts tracking_number, assigned_team (a supported name or null), expected_version and a reason in note. GET /api/demo/staff/complaints?unassigned_only=true filters before counting and pagination. Tracking responses expose assigned_team and a separate assignment_history list alongside existing status history.

At the assignment milestone, 18 Python tests and 5 Node regression tests passed. New tests cover assignment/reassignment/unassignment, filtering before pagination, persisted history, authorization, invalid inputs, conflicts between status and assignment, and repeatable migration from the legacy schema. A live local API check assigned an explicitly fictional complaint to Road Maintenance, removed it from the Unassigned queue and confirmed its tracking history. Review also fixed disappearing conflict messages after a queue refresh and checked delayed selection/filter responses. The [browser walkthrough](prototype-test-results.md) subsequently checked the assignment controls.

## Storage separation and persistence

- Genuine NYC input: data/extracts/nyc311_dot_pothole_2025_01/records.json, read-only in Docker.
- Research review events: data/state/reviews.sqlite3.
- Demo complaints and their history: data/state/demo-complaints.sqlite3, a physically separate database.
- Demo staff key: data/state/demo-staff-key.txt.

Docker stores state in the existing review_state named volume, mounted at /app/data/state. It persists across ordinary container restarts; deleting the volume deletes demo and review state. Host data/ is Git-ignored and excluded from image builds; container volumes are not part of the repository. Demo complaints do not enter the research summaries, model evaluation, extraction files or n8n research interpretation queue. The demo remains available even when the genuine research extract is absent.

## API and security boundaries

- POST /api/demo/complaints: validate and create a demo complaint.
- POST /api/demo/track: look up one complaint using its bearer tracking number.
- GET /api/demo/staff/complaints: staff-key-protected, paginated queue.
- POST /api/demo/staff/status: staff-key-protected, version-checked transition and public history note.
- POST /api/demo/staff/assignment: staff-key-protected, version-checked team change and public assignment history.

POST requests also require the current local session token and same-origin browser requests. That token prevents some cross-origin browser writes; it is public to the local page and is not staff authorization. Staff authorization separately checks X-Demo-Staff-Key. All SQL uses bound values, browser output uses textContent, and input lengths and category/status choices are validated. Refresh pages after server restarts to obtain the new session token.

No multi-user login, rate limiting, public deployment, identity verification, guaranteed submission idempotency or personal-data retention service is provided. If a network interruption occurs after submission, avoid blindly resubmitting; staff can check the queue for the fictional record. Production use requires a separate security and privacy design. This feature should stay on localhost.

## Verification performed

The original workflow review passed fourteen Python tests, with two Node browser-state tests added separately; the general walkthrough later recorded 18 Python and 6 Node tests. These cover the existing research checks, demo lifecycle, tracking after restart, validation, staff authorization, malformed-header rejection, persistent staff-key creation, same-origin enforcement, transition rules and stale-version rollback. Synthetic fixtures use temporary databases. A browser test created one explicitly fictional demo complaint; an authenticated local API test moved it to In review, and the browser tracking history showed that update. It remains labeled fictional in demo storage. The genuine research count remains 3,693 and its saved checksum remains unchanged.

Review fixes also prevent late staff-queue responses from repopulating a locked workspace, disable locked pagination, clear a previous tracking result before a new lookup, and create key files with restrictive POSIX permissions at creation time. Two additional Node regression tests exercise the late-response and failed-tracking behavior using minimal DOM/fetch stubs; these are not full browser or visual tests. Run them with `node --test tests/test_demo_ui.js`; CI includes them. The Python tests exercise API and persistence. Windows file access still depends on the user's filesystem ACLs.

See the [Lahore results](lahore-pilot-acceptance-results.md) for later regression coverage.

The subsequent [complete prototype walkthrough](prototype-test-results.md) verified the staff assignment controls and full status journey in an isolated browser test. That review also fixed tracking input validation for lowercase codes and copied surrounding spaces, with a sixth Node regression test.

---

[Documentation index](README.md) · [Project overview](../README.md)
