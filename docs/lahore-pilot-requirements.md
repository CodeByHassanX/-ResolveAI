# Lahore pilot requirements — draft

Date: 2026-12-17. Planning exercise requested by the owner; not approval to implement or deploy. Lahore and the service below are the working scope for this draft. No official partnership, real collection service or validated demand is established.

## 1. Goal — what we want to demonstrate

A person can report fictional household garbage not collected, receive a tracking number and see demo staff progress. Staff can assign a fictional collection team and record public updates. The exercise measures whether people understand this workflow, not whether actual garbage collection improves.

Evidence and uncertainty: see [Pakistan adaptation plan](pakistan-adaptation-plan.md). Official-source material describes existing complaint services and a Non Collection of Waste category. Our labels, roles, statuses and handling rules below are proposed demonstration requirements, not verified official procedure.

## 2. People and scope — who uses it

| User | Proposed task |
| --- | --- |
| Fictional resident | Submit and privately save the tracking number; view updates |
| Demo dispatcher | Review reports and manually assign the Waste Collection Demo Team |
| Demo collection team | Represent work progress through staff updates; no real dispatch occurs |

The dispatcher and team are simulated roles using the existing local staff workspace, not separate staff accounts or permissions. Use fixed city **Lahore** and fixed area **Fictional Lahore Demo Area**; the area is not an official service boundary. Keep saved generic demo complaints working and keep the genuine NYC research view separate. New pilot records must be distinguishable from earlier generic demo records. Do not backfill Lahore or a Lahore area onto old records whose location was never established; any storage migration must preserve their tracking codes, versions and histories.

## 3. Form — what the person enters

| Field | Proposed rule |
| --- | --- |
| Title | Required, 5–120 characters after trimming; reuse existing validation |
| Complaint type | Fixed for this pilot: Non Collection of Waste; keep other saved demo categories compatible |
| Description | Required, 20–3,000 characters after trimming; fictional details only |
| City and area | Show the fixed demo values clearly; store/return them consistently with the pilot complaint |
| Nearby landmark | Optional fictional landmark, up to 160 characters; precise home address not needed |

No real name, phone, CNIC, GPS coordinates or photos are needed. The official form's contact requirements are not being copied into the prototype. Submission must clearly say **local demo; not sent to an authority**. Tracking continues to use a private random DEMO code; anyone with it can read the complaint and public notes.

## 4. Staff workflow — what happens next

Retain the existing allowed status transitions and shared version checks. The usual path is Submitted → In review → In progress → Resolved; existing return-to-review and reopen transitions remain available. These are ResolveAI demo labels.

The new Waste Collection Demo Team is a proposed selectable team. Assignment remains manual and separate from status; Unassigned filtering, reasons and assignment history must continue to work. Keep existing team options compatible. Every saved status/team change needs the existing public note validation (5–500 characters after trimming) and staff protection. Notes are saved with allowed status transitions or team changes; the current app has no standalone note-only update. A demo Resolved label records a staff statement, not independent proof of collection.

No new resident reply, feedback or photo endpoint is proposed for this first change. Clarification and disputes below are discussion exercises handled by the tester and demo staff.

## 5. Five fictional scenarios — how we check it

| Scenario | Proposed human handling and expected result |
| --- | --- |
| Complete report | Submit a fictional missed-collection report; assign the demo team and progress to Resolved. Tracking shows both histories. |
| Unclear location | Start with a new Submitted report. Staff move to In review with a public note that the fictional location needs clarification. Discuss clarification outside the app; do not invent a contact channel or mark the work resolved. |
| Repeat report | Submit a second fictional report of the same issue. It gets its own tracking code; staff can note a possible repeat without publishing another complaint's private code. No automatic merge or duplicate-detection claim. |
| Wrong service type | Start with a new Submitted report. A tester describes a pothole instead of missed collection. Pilot instructions explain the supported service. If submitted anyway, staff flag it in an In review note without assigning a collection team or claiming official forwarding. |
| Disputed resolution | Tester says the fictional waste remains after Resolved. Demo staff reopen to In review using the existing transition and explain why. Earlier history remains visible; no resident dispute-submission feature is implied. |

## 6. Language and acceptance — what counts as success

Propose Urdu/English labels and an appropriate right-to-left layout when Urdu is selected. Draft examples for local-reader review: **Submit complaint / شکایت درج کریں**, **Track complaint / شکایت کی صورتحال دیکھیں**, **Waste not collected / کچرا جمع نہیں کیا گیا**. These translations have not been user-tested. Do not automatically translate or rewrite saved complaint text. Preserve existing category, team and status API values; add the proposed pilot category and team without renaming old values. Translate display labels rather than stored/API identifiers. The language selector must update labels and direction without submitting a complaint, clearing entered text or rewriting history.

After an agreed implementation, a tester should complete all five scenarios and record pass/fail, confusing wording and any help needed. Technical acceptance requires all five expected outcomes, successful lowercase/copied-space tracking, preserved history after page reload and a staff lock that clears the queue and editors. Record both successful steps and failures; unresolved failures keep technical acceptance open. Also verify that old demo records still open, unsupported staff updates are rejected, and NYC counts/source files are unaffected. Run the existing tests plus checks for the changed pilot fields, category/team compatibility and language controls. Record results honestly; technical checks are not stakeholder acceptance.

## 7. Boundaries and next learning task

Keep synthetic pilot complaints in ignored demo storage, separate from genuine NYC records. No new AI, official integration, outbound notifications, uploads, maps or public deployment is included. Real local data access, service boundaries and official routing remain unvalidated.

Owner exercise: read scenario 2 and explain **what staff should do when the location is unclear, and why they should not mark it Resolved**. Record the answer and any wording changes before agreeing to implementation. Documentation review is complete for the owner-authorized local commit; implementation and the learner exercise remain pending. No push is authorized for this requirements update.
