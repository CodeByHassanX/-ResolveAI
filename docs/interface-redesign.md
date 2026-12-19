# ResolveAI interface redesign

**Design review · 2026-12-17**

Separate pages keep the resident tasks short and give staff room to review the queue and complaint history. The application runs locally.

## Navigation and design

The [home page](../frontend/pages/index.jsx) offers direct links to submit and track a report. On narrow screens, open the menu beside the language buttons for the staff workspace or research dashboard. Press Escape to close the menu and return focus to its button. Tapping outside the menu or moving keyboard focus outside also closes it. On larger screens these links appear in the header. The illustration is an original stylized Lahore skyline. It does not show live locations.

The [shared header](../frontend/components/SiteHeader.jsx) and footer appear on both workflows. [Tailwind CSS](../frontend/styles/globals.css) supplies the shared theme, responsive layouts and interaction states. The [button and card components](../frontend/components/ui/) adapt the shadcn/ui New York design for JavaScript. Existing forms and dynamic tables retain their browser controllers and page-specific styles. The font, icons and illustration are served locally.

## English and Urdu

Choose **English** or **اردو** above the page content. Use the same buttons to switch back while filling out a form. The choice applies immediately, without submitting anything. New page loads use the last choice in this browser for the same site. When browser storage is blocked, the buttons still work on the current page. English is the default.

| English | اردو |
| --- | --- |
| Submit a complaint | شکایت درج کریں |
| Track a complaint | شکایت کا حال دیکھیں |
| Staff workspace | عملے کا صفحہ |
| Problem still exists | مسئلہ ابھی تک موجود ہے |
| Reopen for review | جائزے کے لیے دوبارہ کھولیں |
| Keep resolved | حل شدہ رہنے دیں |

The [language script](../frontend/lib/i18n.js) updates interface text, placeholders, accessible labels and document direction. [Shared styles](../frontend/public/languages.css) mirror the layout and keep private codes readable left to right. Only the language code is persisted by the switcher. The original complaint, landmark, explanations, staff notes, agency descriptions and stored API values remain unchanged. Browser-provided validation prompts may follow the browser language.

### Responsive workflow tests

Run the [browser checks](../README.md#verification) against temporary storage. The [responsive scenarios](../frontend/e2e/responsive.spec.js) exercise the home actions, language changes during entry, staff assignment, analytics, status updates and resident tracking at 1440 and 375 pixels. They also check page width and mobile keyboard navigation. A separate 320-pixel check opens Research without a local NYC snapshot, verifies the message in both languages and returns to the complaint portal. The dashboard hides the filters and review form until the snapshot loads. See the [runbook](runbook.md) for setup instructions.

### Earlier manual verification

| Environment | Observed result |
| --- | --- |
| Desktop browser | Submitted a fictional Lahore complaint in Urdu, assigned the waste team, advanced through review and progress to resolution, requested review and reopened it. Both languages showed the outcome and original notes. |
| 320 × 740 browser viewport | Repeated the workflow with a second complaint, filtered unassigned reports and kept the complaint resolved with an explanation. The decision and language survived reload. No page-wide horizontal overflow was observed. |
| Switching during entry | Complaint text, team choice, assignment note and resident explanation survived switching to English and back to Urdu. Locking cleared staff access. |
| NYC research | Filtered the loaded snapshot to the single flagged record, switched language and saved a temporary annotation in isolated test storage. Source descriptions stayed in English. |

These walkthroughs used isolated local storage and a synthetic key. The phone check used a resized browser. Physical-device testing and review by Urdu-speaking residents and staff remain open.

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

The review also verified source integrity and Git exclusions. Editing a tracking number now clears stale results, and a regression test covers delayed lookup errors. The staff form skips a redundant keyboard stop. See the [Lahore scenario results](lahore-pilot-acceptance-results.md) for subsequent workflow checks. Urdu usability remains open.

---

[Documentation index](README.md) · [Project overview](../README.md)
