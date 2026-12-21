# SQLite complaint inventory and backup verification

**Snapshot** 19 December 2026, 03:12:29 UTC (08:12:29 Pakistan time). **Scope** Fictional complaint records only. No migration or source edits.

## Complaint inventory

At capture, the running Compose API used the Docker volume. The native Python environment had a separate complaint database. Each was opened read-only and backed up independently. The counts below describe the snapshots. The two unresolved reports are the same two counted under In review.

| Status | Docker | Native |
| --- | ---: | ---: |
| Submitted | 0 | 0 |
| In review | 2 | 0 |
| In progress | 0 | 0 |
| Resolved | 0 | 0 |
| **Total complaints** | **2** | **0** |
| **Unresolved complaints** | **2** | **0** |

**In review** is a recorded complaint status. It does not establish that anyone is actively working on the case. A **pending review request** means a resident challenged a resolution and awaits a decision. Neither database had a pending request.

| History or workload measure | Docker | Native |
| --- | ---: | ---: |
| Currently assigned | 1 | 0 |
| Currently unassigned | 1 | 0 |
| Status events | 4 | 0 |
| Assignment events | 1 | 0 |
| Resident review requests | 0 | 0 |
| Staff review decisions | 0 | 0 |
| Pending review requests | 0 | 0 |

Both Docker complaints have a Submitted event. Their current statuses agree with the latest status events. The assigned complaint has one assignment event matching its current team. The unassigned complaint has no assignment event. Neither has the initial unassigned event created by the [current submission workflow](../backend/resolveai/demo.py). The source and backup histories matched, so the gaps predate the backup. Their cause is unknown. Preserve the original histories without inventing events.

## Backup evidence

Two independent SQLite backups and a private verification manifest were saved outside the repository under the Windows user’s Local AppData in the ResolveAI private backup directory. The Windows access rules on the backup directory and its files grant access only to the account that created them. No database files, hashes, private codes, staff keys, complaint text or identifiers are included in this document. The separate NYC research store and application secrets were outside the backup scope.

| Check | Docker | Native |
| --- | --- | --- |
| SQLite integrity and foreign-key checks on source, backup and restored database | Passed | Passed |
| Saved file SHA-256 matched the captured backup bytes | Passed | Passed |
| Temporary restore reopened successfully | Passed | Passed |
| Schema, all rows across five tables and pending view matched the source snapshot by digest | Passed | Passed |
| Pending view matched requests without decisions | Passed | Passed |

SQLite’s backup API captured a consistent read transaction for each source. Each saved file was reopened read-only, restored to a separate temporary database and checked again. Temporary restore files were removed. The manifest retains the UTC times, counts and verification digests privately.

### Independent recheck of the saved files

Both saved files matched the original manifest’s SHA-256 values. Each restored in memory and passed integrity and foreign-key checks. The restored schema and data digests, status totals and pending counts matched the manifest. This verifies recovery of the captured data. It does not verify application startup, staff sign-in or changes made after capture.

### Recovery rehearsal on 21 December 2026

Both private files matched their original manifest SHA-256 values. Each was opened read-only and restored to its own in-memory SQLite database. Integrity and foreign-key checks passed. Schema, rows in all five complaint tables and the pending view matched across each backup, restore and current source. The counts above still matched. The Windows access rules on the backup directory, files and manifest granted no other account access.

This verifies the two captured complaint databases at the time of review. It does not test restarting the application with restored files, recovering credentials or surviving device loss. These files do not back up PostgreSQL.

### If SQLite recovery is needed

1. Pause writes and preserve a separate copy of the current state before any replacement. Identify the correct source. The empty native copy must never replace the Docker complaint database.
2. Locate the matching snapshot under the current user's Local AppData in the ResolveAI private backup folder. Match its filename and SHA-256 against the private manifest. Stop if either differs.
3. Use the SQLite backup API to restore from the read-only snapshot to a new private file outside Git. Reopen it, run integrity and foreign-key checks, then compare schema, rows, pending reviews and counts with the verified snapshot. Preserve the known history gaps.
4. Verify tracking and staff access against an isolated application copy with separate configuration before any approved cutover. Keep the original available for rollback. Do not put complaint records or credentials in verification logs.

## Before migration

1. Confirm Docker is the authoritative source at cutover. Keep the native snapshot separate.
2. Continue handling the two open complaints in the current demo. Assign the unassigned case through the normal staff workflow when appropriate. Do not close reports just to enable migration.
3. Before switching, finish active work or approve a [continuity plan](database-design.md#sqlite-migration-strategy). Include missing initial events in rehearsal fixtures. Repeat the inventory, backup and restore check after pausing writes.
4. These backups are on the same computer as the source. Arrange a separate protected copy before relying on them for device loss. Restoring application configuration and staff access is a separate task.
