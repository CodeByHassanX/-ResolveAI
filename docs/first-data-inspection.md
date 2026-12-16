# First real-data inspection: DOT pothole requests

## What we are doing

We are learning to read genuine records before building software or AI. The selected first exercise is NYC Department of Transportation (agency `DOT`), Problem `Street Condition`, Problem Detail `Pothole`. This is a learning-sample choice, not final approval of the product scope or evidence that this agency needs another tool.

DOT provides a pothole reporting/status route on its [official customer-service page](https://www.nyc.gov/html/dot/html/contact/customer-service.shtml). Exact category values were confirmed in the records returned by the [official NYC311 API](https://data.cityofnewyork.us/resource/erm2-nwe9.json). See the [field mapping](data-evidence-mapping.md) for metadata meanings.

## Our simple question

**For these 20 selected records, what interval is recorded between request creation and agency closure?**

This asks about recorded events. It does not ask whether DOT is fast or slow, whether a deadline was breached, or whether a repair was independently verified.

## How the sample was obtained

- Genuine source: dataset `erm2-nwe9`, not synthetic examples or a third-party mirror.
- Filter: `agency = 'DOT'`, `complaint_type = 'Street Condition'`, `descriptor = 'Pothole'`.
- Creation window: January 1, 2025 inclusive through February 1, 2025 exclusive.
- Ordering: `created_date ASC, unique_key ASC`; limit 20; no status or closure-date filter.
- Retrieved at: `2026-12-16T14:59:02.7329207Z`.
- Only eight fields were requested; no incident addresses, coordinates or contact details were requested.
- The initial Python HTTPS attempt failed certificate verification and saved no sample. PowerShell's verified HTTPS connection succeeded; certificate verification was not disabled.

The source can change. The exact encoded query, retrieval time and saved JSON checksum are recorded locally in `data/samples/nyc311_dot_pothole_2025_01/provenance.json`. This bounded, deliberately ordered sample is not random or representative of a month, year, borough or agency.

## Files on your computer

- `data/samples/nyc311_dot_pothole_2025_01/sample.json`: the source response, saved as UTF-8.
- `data/samples/nyc311_dot_pothole_2025_01/sample.csv`: the same selected fields in table form, with source timestamp strings preserved.
- `data/samples/nyc311_dot_pothole_2025_01/provenance.json`: where, when and how we obtained the data.
- [Download script](../scripts/inspect-nyc311-sample.ps1): PowerShell 7.5+ script to repeat the query. It refuses to overwrite an existing sample by default. Using `-Refresh` explicitly replaces it and may return changed records; preserve the original separately if needed. The observations below describe the original retrieval, not a later refresh.

The data directory is ignored by Git. A CSV table can make reading easier, but the saved JSON remains the reference for checking omitted versus blank values. The script preserves timestamp strings rather than converting them to a machine-local timezone.

For a fresh checkout without the local sample, run `./scripts/inspect-nyc311-sample.ps1` from the repository root in PowerShell 7.5+. This contacts the official public API, requires internet access, and saves data locally. It checks category, identifier uniqueness and creation-window membership before saving; these checks do not establish broader data quality. Only use `./scripts/inspect-nyc311-sample.ps1 -Refresh` when intentionally replacing the existing files.

## What was actually observed

The retrieved sample has 20 distinct request IDs. All 20 rows have creation dates, closure dates, status and resolution descriptions. All are marked `Closed`. Their descriptions report inspection and repair. This is an agency-recorded outcome, not independent verification. Other fields and other records have not been assessed comprehensively.

Three genuine examples are below. Intervals are rounded differences between the displayed timestamp values, calculated without a timezone conversion; they are illustrative calendar-hour differences, not validated working hours or a performance metric.

| Request ID | Created (source timestamp) | Closed (source timestamp) | Recorded interval, approximately |
| --- | --- | --- | --- |
| 63575321 | 2025-01-01T02:27:33.000 | 2025-01-02T12:40:00.000 | 34.21 hours |
| 63585580 | 2025-01-01T02:31:08.000 | 2025-01-06T10:20:00.000 | 127.81 hours |
| 63580421 | 2025-01-01T02:55:52.000 | 2025-01-06T11:00:00.000 | 128.07 hours |

Timezone conventions still need confirmation before formal duration analysis. No model, SLA-breach labels, general agency statistics or claims of business impact were produced.

## Your practical exercise — read three rows

1. Open `sample.csv` in a text editor or spreadsheet viewer. Each row is a request record; each column describes one attribute.
2. Find request `63575321`. Compare `created_date` with `closed_date`: these mark recorded creation and closure, not the beginning and end of active repair work.
3. Read `status` and `resolution_description`. Explain the difference between an agency reporting repair and independent confirmation that the road condition was fixed.
4. Compare that row with `63585580` and `63580421`. Explain why different recorded intervals alone do not establish negligence, urgency or a missed obligation.

No additional download or code changes are needed for this exercise. If you prefer PowerShell, inspect the first three records locally with:

```powershell
Get-Content -Raw 'data/samples/nyc311_dot_pothole_2025_01/sample.json' |
    ConvertFrom-Json -DateKind String |
    Select-Object -First 3 unique_key, created_date, closed_date, status, resolution_description |
    Format-List
```

This reads the existing sample; it does not contact NYC or modify files. It requires PowerShell 7.5+.

## What remains unknown

We have not validated user demand, independent repair outcomes, complete handling histories, agency-specific obligations, or whether these records resemble typical requests. This exercise establishes that a small genuine sample can be retrieved and inspected. It does not validate ResolveAI's business problem or justify model development.
