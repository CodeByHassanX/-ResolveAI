# ResolveAI interface redesign

Date: 2026-12-17. Local implementation reviewed for the owner-authorized commit; no push authorized. This remains an independent demonstration, not a government service.

## Where to go

| Screen | Address | Purpose |
| --- | --- | --- |
| Overview | `/` or `/demo` | Clear entry points and an explicitly illustrative complaint journey |
| Submit a complaint | `/demo/submit` | Fictional report form, Lahore context and a receipt with a selectable private tracking number |
| Track a complaint | `/demo/track` | Private code lookup, current status, assigned team and separate progress/assignment timelines |
| Staff workspace | `/demo/staff` | Staff-key access, Unassigned filter, paginated queue and selected-record detail/actions |
| NYC research | `/research` | Existing genuine NYC analysis; same research APIs and source data |

The root URL now opens the resident home page. Old `/demo` bookmarks open that home page too. The research dashboard moved to `/research`; it has not been removed. Resident and staff pages link to one another without putting a tracking code or key in a URL, browser storage or analytics.

## Using the new screens

1. From the home page, select **Submit a complaint**. Use fictional details, submit, and save the private tracking number shown in the receipt.
2. Open **Track a complaint** and paste that number. Lowercase and copied surrounding spaces still work.
3. Open **Staff workspace**, enter the existing local demo staff key and select **Load staff queue**. Navigation/reload clears page-memory staff access, so returning to this page requires the key again.
4. Select a report to read its description, location and progress history. Choose an allowed status and public note, or choose a team and assignment reason. Save and reselect before another change.
5. Use **Lock workspace** when finished. A resident can return to tracking to request the latest saved information; pages do not claim real-time push updates.

See the [Lahore guide](lahore-demo-guide.md) for key retrieval and the [workflow guide](demo-complaint-workflow.md) for access and persistence boundaries.

## Design and behavior

- Shared navigation, consistent navy/teal palette, warm backgrounds, clearer spacing, prominent actions and separate help text.
- Distinct resident forms and a staff queue/detail layout; there is no resident-facing list of complaints.
- Status badges, explicit empty/error/success states, timestamps displayed in the browser's local timezone, and readable event timelines. Original timestamp strings remain stored unchanged.
- Responsive grids and staff table-to-card layout at phone widths. Keyboard focus outlines, skip links, semantic forms, status announcements and focus on receipts/selected records are provided; no accessibility certification is claimed.
- The home-page journey is labeled illustrative and is not a fetched complaint or invented live performance metric.
- Shared JavaScript initializes only controls present on its screen. Session initialization is awaited before POST requests; saves cannot repopulate a locked staff workspace. Filtered pagination recovers if its final page becomes empty after assignment.
- No schema, model, API authorization, staff-key configuration or source-data change is required. Existing tracking numbers, team assignments and histories remain compatible. No paid UI dependency, external font or asset service is introduced.

## Verification

- 22 Python tests passed, including separate page routes, protected assets, existing workflows and data separation.
- 12 Node browser-state tests passed, including screen-specific initialization, late responses after locking, tracking normalization and recovery from an emptied final queue page. JavaScript syntax and Git whitespace checks passed.
- An isolated browser test used temporary storage and a synthetic staff key on localhost port 8001. It navigated home → submission → receipt → tracking → staff assignment and status progression through Resolved → locked staff → resident tracking. Both histories and Lahore metadata were retained.
- Responsive inspection at 390 and 320 pixels verified mobile layouts; all four screen widths stayed within the narrow viewport. At 320 pixels, a second fictional report was submitted, reviewed without assignment, filtered as Unassigned, and tracked successfully with the clarification note. Desktop and phone screenshots were visually inspected. Temporary viewport settings were reset and the test server was stopped.
- No browser console errors were returned for the test tab. This is functional and visual inspection, not a full assistive-technology audit, real-device matrix or performance benchmark.

The normal local Docker app was rebuilt with the redesigned screens. Genuine NYC source checksum and Git data/key exclusions were checked. No records, keys or tracking numbers from testing are included in these documents. This redesign does not complete Urdu support or the remaining Lahore scenario acceptance work. Review also dismissed outdated tracking lookups after input edits, added a regression check for late errors, and removed a redundant hidden-label keyboard stop from the staff form. Publication requires a separate push instruction.
