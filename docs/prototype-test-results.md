# Prototype workflow test results

These historical checks used the previous directory layout. See [current verification commands](../README.md#verification) for the split application.

Date: 2026-12-17. Scope: technical testing by the development assistant, not stakeholder validation or owner acceptance.

## Test environment

The same application code ran on localhost port 8001 with a temporary SQLite database, fictional complaint and synthetic staff key. The browser used the actual forms and buttons. Saved demo complaints and the real staff key on port 8000 were not used for this walkthrough. The temporary test server was stopped afterward.

## Browser results

| Action | Observed result |
| --- | --- |
| Submit fictional complaint | Receipt and random tracking number displayed; Submitted and Unassigned shown |
| Track complaint | Saved description and initial histories displayed |
| Load staff queue and enable Unassigned filter | One fictional complaint listed |
| Assign Road Maintenance | Saved team and reason; record removed from Unassigned queue |
| Reassign General Services | Team and additional history entry saved |
| Release to Unassigned | Complaint returned to filtered queue; history retained |
| Repeat identical assignment | Rejected; explanation remained visible after queue refresh |
| Update status | Submitted → In review → In progress → Resolved saved through forms |
| Track resolved complaint | All four status events and four assignment events displayed |
| Select complaint then lock workspace | Queue and editing forms cleared |
| Reload page and track | Saved resolved complaint and both histories remained available |
| Copy lowercase tracking code with surrounding spaces | Passed after the fix below |

No browser console errors were returned for the test tab. This was a desktop functional walkthrough, not a full mobile, accessibility, load or security audit. Restart persistence and stale update rejection are covered by automated tests rather than a server restart or simultaneous-browser walkthrough in this session.

## Issue found and fixed

The HTML tracking pattern required an uppercase DEMO prefix. Browser validation therefore prevented an entirely lowercase tracking number from reaching the existing normalization code. Updated the pattern to accept either case and surrounding whitespace while retaining the expected code format. The lookup still trims and uppercases before calling the API. Added a regression test and verified the formerly failing input in the browser.

## Automated verification at the general walkthrough milestone

- `python -m unittest discover -s tests -v`: 18 passed.
- `node --test tests/test_demo_ui.js`: 6 passed.
- `node --check web/demo.js`: passed.
- `git diff --check`: passed.

Synthetic test fixtures stay in temporary storage. Genuine NYC data and operational demo storage remain outside Git. Subsequent [Lahore tests](lahore-pilot-acceptance-results.md) expanded this coverage.

---

[Documentation index](README.md) · [Project overview](../README.md)
