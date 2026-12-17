# January 2025 DOT pothole extraction and validation

Extraction date: 2026-12-17. This is a bounded public-data extract, not the full NYC311 dataset. It does not establish independent repair outcomes or validate staff demand for ResolveAI.

**Key finding.** One Pending request contained a closure date. The [analysis rules](prototype-specification.md) retain it in the cohort and exclude it from closed-request intervals.

## Step 1 — choose records by creation date

We used the [broader sample plan](broader-sample-plan.md): agency `DOT`, problem `Street Condition`, detail `Pothole`, created January 1, 2025 inclusive to February 1 exclusive. There is no status, closure-date or location filter. This keeps requests in the creation-period cohort regardless of their later recorded outcome.

## Step 2 — count before downloading

The [extraction script](../scripts/extract-nyc311-january.ps1) asks the [official API](https://data.cityofnewyork.us/resource/erm2-nwe9.json) for daily counts first. It stops if the total is zero or exceeds its 10,000-row cap. That cap bounds this exercise; it is not a claim about the API's maximum capacity.

## Step 3 — retrieve only the planned fields

The script requests the same eight fields as the learning sample, explicitly ordered by `created_date` and `unique_key`, with a 10,000-row limit. The verified total was below that limit, so one request-level response sufficed; no pagination was needed. No address, coordinate or contact fields were selected.

The returned response is saved as JSON. A CSV provides a table view. Date strings are preserved rather than converted to the computer's timezone. The retrieval timestamp was **2026-12-17T04:03:30.9200665Z**. Status and agency information reflect this retrieval, not necessarily the state on January 31, 2025.

## Step 4 — reconcile and keep the evidence

The script repeats the daily-count query and checks that the downloaded rows match both aggregate responses, by total and by creation day. It also checks request identifiers, creation-window membership and category membership. Missing or unparseable closure dates and closure-before-creation counts are reported, not silently repaired or dropped.

Independent local checks confirmed CSV/JSON agreement, the JSON checksum, category filters and unchanged original 20-record sample. Matching counts do not guarantee an immutable source snapshot; values could change without affecting counts. A matching local hash detects later changes relative to the saved provenance, not independent authenticity of agency outcomes.

## Observed results for this extract

| Check | Observed result |
| --- | ---: |
| Returned records / distinct request IDs | 3,693 / 3,693 |
| Creation days represented | 31 |
| Daily counts match before and after download | Yes |
| Status Closed | 3,665 |
| Status Pending | 28 |
| Missing closure dates | 27 |
| Unparseable nonmissing closure dates | 0 |
| Closure timestamp earlier than creation | 0 |

All selected fields other than `closed_date` are populated in this response. This says nothing about completeness of unselected fields or real-world reporting coverage.

Cross-checking status and dates found 3,665 Closed records with dates, 27 Pending records without dates, and **one Pending record with a closure date**. Preserve the last case for investigation: we have not established whether it is an error, a reopened request or another workflow convention. Do not automatically mark it resolved or include it in a closed-only duration summary. No SLA assessment or formal duration analysis was performed in this extraction task.

## Files kept locally, outside Git

Directory: `data/extracts/nyc311_dot_pothole_2025_01/`.

| File | Purpose |
| --- | --- |
| `records.json` | Saved source response |
| `records.csv` | Table view with the same selected fields |
| `provenance.json` | Queries, retrieval times, checksum, before/after aggregate results and limitations |
| `quality-summary.json` | Basic recorded-value checks and status counts |

The original `data/samples/nyc311_dot_pothole_2025_01/` remains unchanged. Both directories are Git-ignored and have no tracked files.

## Inspect the local extract

There is no need to download it again. Open `records.csv` in a text editor or spreadsheet viewer, or use PowerShell 7.5+ from the repository root:

```powershell
Import-Csv 'data/extracts/nyc311_dot_pothole_2025_01/records.csv' |
    Group-Object status |
    Select-Object Name, Count
```

This reads the local CSV and counts the rows for each status. It does not contact NYC or change files. Next, display the Pending records:

```powershell
Import-Csv 'data/extracts/nyc311_dot_pothole_2025_01/records.csv' |
    Where-Object status -eq 'Pending' |
    Select-Object unique_key, created_date, closed_date, status |
    Format-Table
```

Your first task: compare those statuses with closure dates and explain why a missing date and a Pending status are different pieces of information. We will define duration eligibility and handle exceptions before calculating broader statistics.

## Reproduction on a fresh checkout

With PowerShell 7.5+ and internet access, run `./scripts/extract-nyc311-january.ps1`. It performs three public API reads and saves a validated bounded extract only after count reconciliation. If the destination directory already exists, it stops before any network request. Do not delete or replace the current extract merely to rerun this exercise. If the source changes, future results may differ.

## Boundaries

The cohort is one winter month, not a representative year or a controlled evaluation. Unique request IDs are not unique potholes. Closed status and agency explanations are not independent repair verification. Partial failures during local file writing can leave an incomplete directory; check all output files and checksums before using an extract. No model, dashboard or operational automation has been implemented by this step.

---

[Documentation index](README.md) · [Project overview](../README.md)
