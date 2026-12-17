# Results: inspecting our first 20 NYC311 records

Inspection date: 2026-12-17. These results describe only the saved learning sample, originally retrieved on 2026-12-16. No new records were downloaded. See [the first inspection guide](first-data-inspection.md) and [field meanings](data-evidence-mapping.md).

## What we checked

The source-response checksum matches the saved provenance record. All 20 rows belong to DOT / Street Condition / Pothole and fall inside the requested January 2025 creation window. There are 20 distinct, nonmissing request identifiers and no missing values in the eight selected fields. All creation and closure timestamps parse, and no closure precedes creation.

These are limited checks, not certification that the records are accurate or complete representations of real events. The matching checksum verifies consistency with the locally recorded file hash; it is not independent authentication of agency records. Unique request IDs do not establish unique potholes.

## What we found

| Check or calculation | Result for this sample |
| --- | --- |
| Number of records | 20 |
| Recorded status | All 20 Closed |
| Creation coverage actually observed | January 1, 2025, 02:27:33 through 07:00:23 |
| Agency explanation | All 20 descriptions report inspection and repair |
| Shortest recorded creation-to-closure interval | 28.05 hours |
| Median recorded interval | 42.10 hours |
| Mean recorded interval | 52.28 hours |
| Longest recorded interval | 128.07 hours |

Intervals were calculated as closure minus creation using the source timestamp strings without timezone conversion. They are illustrative calendar-hour differences, not validated working hours, official DOT indicators or confirmed repair durations. Timezone conventions remain to be verified before formal analysis. Calculations used full precision before rounding to two decimal places.

In simple terms, the median is the middle value after ordering the 20 intervals; with an even count, it averages the two middle values. The mean adds the intervals and divides by 20. The larger mean here reflects longer intervals pulling the average upward. Neither statistic describes DOT's typical performance beyond these selected records.

## What these results do not prove

- The agency reports repair; we have no independent confirmation of road conditions.
- The interval includes any waiting between recorded events; it does not measure continuous repair work.
- All rows being closed does not imply every DOT request is closed or resolved.
- No SLA breach, operational failure, misconduct, unusual delay or reason for delay has been established.
- Zero missing fields in these rows does not establish quality across the full dataset.

## Does this support our starting scope?

**Yes, for learning and a descriptive prototype:** the sample demonstrates accessible records with usable identifiers, categories, statuses, explanations and dates. Basic request counts and recorded-interval displays are feasible to explore, subject to validation on a better-scoped extract.

**Not yet for claims about agency performance or AI development:** the query selected the earliest 20 matches, not a random sample. In practice, all were created in one morning, all have the same status and the same explanation. This supplies no status variation for a closed-versus-not-closed classifier. Separately, it supplies no independently verified repair labels for a resolved-versus-unresolved classifier, and insufficient coverage for useful delay prediction. It also does not validate staff demand or business value.

We can continue the independent public-data portfolio project. Keep the first baseline focused on transparent descriptive analysis, not automated operational decisions. No model, dashboard application or agency integration was implemented during this inspection.

## Next manageable task

Prepare a sampling plan for DOT pothole requests across a complete bounded creation period. Define inclusion rules without filtering out requests based on closure or status, record the extraction cutoff, and decide how to report incomplete or unclassifiable records. A request snapshot is not a historical event log, and recently created requests have had less time to close. Inspect volumes before deciding whether a full bounded extract or a documented sampling method is appropriate. No larger download has been performed or authorized by this results document.
