# Local demo complaint submission and tracking

This feature is a local demonstration. It never submits to NYC, changes genuine NYC311 records or claims a municipality will act. Use fictional details only; no emergencies, contact details or exact home addresses. Demo complaint text and status notes are not AI-generated municipal findings.

## Submit and track

1. Open [the demo page](http://127.0.0.1:8000/demo). The research dashboard also links to it.
2. Enter a title, category, description and optional approximate fictional location.
3. Submit. The initial status is Submitted. Save the random DEMO-prefixed tracking number.
4. Enter that number under Track your demo complaint to see status and the full public status history.

The tracking number is an unguessable bearer access code (96 random bits), not a public sequential ID. Anyone holding it can view the complaint and its updates. Tracking uses a POST body so the number is not placed in URLs or ordinary request-path logs. There is no public list or account-based recovery; staff can locate records through their protected local queue. Do not share the number or put sensitive data in complaints. There is no file upload or email integration.

## Staff updates

Staff access uses a separate random local demo key, never returned by the public session endpoint. For the running Docker app, retrieve it yourself in the project terminal:

```powershell
docker compose exec -T resolveai cat /app/data/state/demo-staff-key.txt
```

Paste it into Local demo staff key, then select Load staff queue. The key stays in page memory and is not saved in browser storage, URLs or source code. Use Lock staff workspace when finished. This is shared-key protection for a localhost demo, not production identity or role management.

Select a complaint, choose an allowed next status, add a short public note, and save. All status notes are visible through the tracking code. The usual progression is Submitted → In review → In progress → Resolved. In review can resolve directly; In progress can return to review; Resolved can reopen to review. Invalid transitions are rejected. Each update checks the version loaded by the staff page; stale updates return a conflict rather than overwrite someone else's work. Status and history are saved in one database transaction.

For a native Python run, the staff key is in data/state/demo-staff-key.txt. Native and Docker runs use separate local state unless explicitly configured otherwise; use the key for the instance you are accessing. The optional RESOLVEAI_DEMO_STAFF_KEY environment variable can supply the key before startup. Do not commit a key or insert it into compose.yaml. Restart after deliberately changing the configured key; replacing a key does not modify complaint records.

## Separation and persistence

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

POST requests also require the current local session token and same-origin browser requests. That token prevents some cross-origin browser writes; it is public to the local page and is not staff authorization. Staff authorization separately checks X-Demo-Staff-Key. All SQL uses bound values, browser output uses textContent, and input lengths and category/status choices are validated. Refresh pages after server restarts to obtain the new session token.

No multi-user login, rate limiting, public deployment, identity verification, guaranteed submission idempotency or personal-data retention service is provided. If a network interruption occurs after submission, avoid blindly resubmitting; staff can check the queue for the fictional record. Production use requires a separate security and privacy design. This feature should stay on localhost.

## Verification performed

Fourteen automated tests passed, including the existing research checks and new demo lifecycle, tracking after restart, validation, staff authorization, malformed-header rejection, persistent staff-key creation, same-origin enforcement, transition rules and stale-version rollback tests. Synthetic fixtures use temporary databases. A browser test created one explicitly fictional demo complaint; an authenticated local API test moved it to In review, and the browser tracking history showed that update. It remains labeled fictional in demo storage. The genuine research count remains 3,693 and its saved checksum remains unchanged.

Review fixes also prevent late staff-queue responses from repopulating a locked workspace, disable locked pagination, clear a previous tracking result before a new lookup, and create key files with restrictive POSIX permissions at creation time. Two additional Node regression tests exercise the late-response and failed-tracking behavior using minimal DOM/fetch stubs; these are not full browser or visual tests. Run them with `node --test tests/test_demo_ui.js`; CI includes them. The Python tests exercise API and persistence. Windows file access still depends on the user's filesystem ACLs.

The container was rebuilt locally. Publication remains subject to a separate push instruction.
