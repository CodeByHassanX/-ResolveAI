# Broader sample plan: January 2025 DOT pothole requests

Plan and count-check date: 2026-12-17. Status: plan drafted; aggregate counts checked against the official public API. **No full dataset or broader request-level extract was downloaded.** Version-control actions are reviewed and authorized separately; they do not authorize extraction or model development.

Follow-up: the project owner subsequently authorized the bounded January extraction. See [the extraction guide](january-extraction-guide.md) for the actual results and checks. The status and proposed steps below describe the original planning stage.

## 1. Our question, in simple words

For DOT pothole requests created in January 2025, what statuses are recorded at extraction, and what creation-to-closure intervals can be calculated for records with valid closure information?

We are describing recorded requests, not proving successful repairs, typical annual performance or a need for a new agency tool. See [field meanings](data-evidence-mapping.md) and [the first 20-record results](sample-inspection-results.md).

## 2. Which records belong in the planned extract?

| Rule | Choice | Reason |
| --- | --- | --- |
| Agency | `agency = 'DOT'` | Keep one agency |
| Problem | `complaint_type = 'Street Condition'` | Keep one broad category |
| Problem detail | `descriptor = 'Pothole'` | Compare similar requests |
| Creation window | `created_date >= '2025-01-01T00:00:00'` and `< '2025-02-01T00:00:00'` | Cover a complete calendar month using source timestamp values |
| Geography | No borough or location filter | Include all locations represented among matching rows |
| Status | No status filter, including missing status | Do not select records based on their later recorded outcome |
| Closure | No closure-date presence or date-range filter | Include missing closure dates and closures after January |

This is a creation-period cohort: membership depends on creation date, not closure date. Records with missing creation dates cannot be assigned to this cohort by this query; their prevalence across the larger dataset has not been assessed. Public records may change over time.

## 3. Why include every status?

Imagine two requests created on the same day: one has a recorded closure and the other does not. Downloading only closed requests removes the second before analysis and gives an incomplete view of the selected creation cohort.

Include all statuses at collection, then report them separately. Calculate closure intervals only for records that meet documented eligibility checks; report how many do not qualify and why. Do not fill missing closure dates with zero or treat a missing date alone as proof that a request is open. A future extract could still contain only closed records: removing the filter avoids deliberate selection, but does not guarantee status variation.

**Important:** statuses retrieved now are not necessarily the statuses that existed on January 31, 2025. A current snapshot cannot by itself reconstruct the historical backlog or every reopening. Closed-only interval summaries remain conditional on observed closure; they do not estimate eventual duration for every request.

## 4. What the count-only queries actually found

Source: [official NYC311 API](https://data.cityofnewyork.us/resource/erm2-nwe9.json), dataset `erm2-nwe9`. Field names were checked against the [official metadata](https://data.cityofnewyork.us/api/views/erm2-nwe9.json).

Two server-side aggregate queries used the inclusion filter above. One returned the total count; the other grouped counts by `date_trunc_ymd(created_date)`. No individual service-request fields or records were returned.

Daily-query retrieval time: **2026-12-17T03:57:57.1525469Z**. Separate query URLs, response rows and retrieval times are saved locally in the ignored file `data/planning/nyc311_dot_pothole_2025_01/aggregate-counts.json`.

| Creation day | Matching rows |
| --- | ---: |
| 2025-01-01 | 138 |
| 2025-01-02 | 165 |
| 2025-01-03 | 57 |
| 2025-01-04 | 63 |
| 2025-01-05 | 114 |
| 2025-01-06 | 199 |
| 2025-01-07 | 231 |
| 2025-01-08 | 170 |
| 2025-01-09 | 164 |
| 2025-01-10 | 71 |
| 2025-01-11 | 42 |
| 2025-01-12 | 144 |
| 2025-01-13 | 162 |
| 2025-01-14 | 172 |
| 2025-01-15 | 184 |
| 2025-01-16 | 143 |
| 2025-01-17 | 59 |
| 2025-01-18 | 24 |
| 2025-01-19 | 28 |
| 2025-01-20 | 112 |
| 2025-01-21 | 126 |
| 2025-01-22 | 171 |
| 2025-01-23 | 143 |
| 2025-01-24 | 63 |
| 2025-01-25 | 37 |
| 2025-01-26 | 99 |
| 2025-01-27 | 141 |
| 2025-01-28 | 142 |
| 2025-01-29 | 120 |
| 2025-01-30 | 157 |
| 2025-01-31 | 52 |
| **Sum / separately queried monthly total** | **3,693** |

All 31 days appeared. The smallest daily count was 24 on January 18; the largest was 231 on January 7. Counts are request rows, not verified distinct incidents or physical potholes. Distinct request-ID counts were not queried. Daily coverage is not proof of complete reporting or data quality, and the cause of daily variation has not been established.

The two queries were sequential reads of a mutable source, not a guaranteed atomic snapshot. Their totals matched at this check; future counts may differ.

## 5. Reproducing the count queries

Send the following parameters to `https://data.cityofnewyork.us/resource/erm2-nwe9.json`, URL-encoding values. These are aggregate-only queries, not download instructions for individual requests.

Common `$where` value:

```sql
agency = 'DOT'
AND complaint_type = 'Street Condition'
AND descriptor = 'Pothole'
AND created_date >= '2025-01-01T00:00:00'
AND created_date < '2025-02-01T00:00:00'
```

Monthly query: `$select=count(*) AS record_count`.

Daily query parameters:

```text
$select=date_trunc_ymd(created_date) AS created_day,count(*) AS record_count
$group=date_trunc_ymd(created_date)
$order=created_day ASC
$limit=32
```

The limit applies to grouped daily rows, not the number of underlying requests being counted. The extra group slot helps detect an unexpected day rather than silently truncating to 31. Validate expected dates and reconcile the daily sum with the monthly count.

## 6. Proposed next extraction — not executed

**Recommendation:** retrieve all matching January rows, counted as 3,693 at the recorded aggregate check, rather than sample the earliest rows. This would be a complete extract of a bounded public-data cohort, not the entire NYC311 dataset or all real-world potholes. The size appears manageable for a first local analysis; this has not yet been verified by a request-level download.

If authorized later:

1. Keep the original 20-record learning sample unchanged. Save the month extract in a separate Git-ignored directory.
2. Initially request the same eight fields: `unique_key`, `created_date`, `closed_date`, `agency`, `complaint_type`, `descriptor`, `status`, `resolution_description`. Do not request addresses, coordinates or contact details for this question.
3. Use deterministic ordering by creation date and identifier and explicit pagination or a sufficient explicit limit. Recheck aggregate counts near extraction; do not assume a default API page contains the entire cohort.
4. Save query, UTC retrieval times, extraction boundaries, returned count and checksums. Check identifiers, filter membership and date coverage. Compare total and daily counts; investigate duplicates, omissions or source updates before claiming completeness.
5. Preserve missing values and source timestamp strings. Establish time conventions and observed status meanings before formal calculations. Include missing, inconsistent and unclassifiable records in the quality report, even if excluded from a particular duration summary.

Matching aggregate counts are necessary reconciliation checks, but do not prove that sequential pages form an unchanged historical snapshot. Source updates can replace or alter records without changing the total. Document this limitation and any observed changes rather than claiming snapshot consistency from counts alone.

One winter month does not represent the year. No conclusions about repair success, service-level breaches, causation or business impact follow from the count results. No broader extraction is authorized merely by this recommendation.

## 7. Next manageable review

Review the cohort rules and explain why filtering on closure would change the population. Then review the proposed bounded extraction before any request-level download. Stakeholder validation remains unavailable; this remains an independent public-data portfolio investigation.
