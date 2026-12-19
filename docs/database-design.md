# ResolveAI PostgreSQL database design

**Status** Reviewed proposal. Owner approval is pending. No schema, application changes or data migration have been applied.

**Scope** The fictional complaint pilot. The [access requirements](authentication-and-access-requirements.md) define who may act. The [review rules](problem-still-exists-requirements.md) define when a resident may challenge a resolution. The [current SQLite implementation](../backend/resolveai/demo.py) is the source for the migration inventory.

## Read the design in one minute

A complaint has two independent relationships. **Ownership** determines how the resident finds it. **Assignment** determines which team works on it. Moving a report to another team leaves the resident’s access unchanged.

For example, a guest reports missed collection and saves a private code. The Waste Collection Demo Team claims the report. Staff see an internal case ID and never need the guest code. If a registered resident submits another report about the same place, that report has its own ID, owner and history. Never merge reports by matching descriptions.

Use PostgreSQL for new complaints and accounts. Keep the NYC JSON snapshot, research annotations in `reviews.sqlite3` and n8n state outside this migration. Keep the current SQLite demo intact until a separate cutover is approved.

## Relationships

The diagram shows the main links in the proposed `portal` schema. A fork means “many” and a circle means “optional”.

```mermaid
erDiagram
    ROLES ||--o{ USERS : defines
    USERS ||--o{ TEAM_MEMBERSHIPS : holds
    TEAMS ||--o{ TEAM_MEMBERSHIPS : includes
    USERS ||--o{ SESSIONS : opens
    USERS o|--o{ COMPLAINTS : owns
    COMPLAINTS ||--o| GUEST_ACCESS : permits
    TEAMS o|--o{ COMPLAINTS : handles
    COMPLAINTS ||--|{ ASSIGNMENTS : records
    COMPLAINTS ||--|{ UPDATES : records
    UPDATES ||--o| REVIEW_REQUESTS : receives
    REVIEW_REQUESTS ||--o| REVIEW_DECISIONS : receives
```

Each new report has **exactly one** resident access path. A registered owner and guest access cannot coexist. Every report starts with one submission event and one unassigned event. A later resolution can receive its own review request even if an earlier resolution was reviewed.

## Column guide

`PK` means primary key, the unique ID of a row. `FK` means foreign key, a reference to an existing row. `UQ` means unique. A trailing `?` means optional. All other columns are required. An FK targets the named table’s primary key unless specified. Use generated UUIDs for new IDs, UTF-8 text for English and Urdu, and `timestamptz` for instants. Record event times on the server and display them in the chosen time zone. Store stable workflow values once and translate labels in the interface.

### Accounts, roles and teams

| Table | Columns | Rules |
| --- | --- | --- |
| `roles` | `code text PK` | Fixed choices are `resident`, `staff`, `administrator`. The access matrix defines allowed actions. No role inherits another role’s rights. |
| `users` | `id uuid PK`, `role_code text FK roles`, `email text UQ`, `password_hash text`, `verified_at timestamptz?`, `disabled_at timestamptz?`, `created_at timestamptz` | Store a consistently trimmed, case-normalized email. Verify before account access. Public registration always creates a resident. Disable accounts without deleting history. |
| `teams` | `id uuid PK`, `name text UQ`, `active boolean`, `created_at timestamptz` | Unique nonblank names. Start with Road Maintenance, Street Lighting, General Services and Waste Collection Demo Team. Unassigned means no team. |
| `team_memberships` | `id uuid PK`, `user_id uuid FK users`, `team_id uuid FK teams`, `started_at timestamptz`, `ended_at timestamptz?`, `granted_by uuid FK users` | End must follow start. A unique partial index on `user_id` where `ended_at` is null allows at most one current team. Close the old membership before opening another. |

Only an active staff account with a current membership in an active team can work on cases. Verify this on every protected action. Reject transfers to inactive or unstaffed teams. If the last staff member is suspended, revoke access immediately and keep the team’s assignments while an administrator restores coverage. Prevent team removal while reports remain assigned. A role change must not give a different person ownership of earlier complaints. For the pilot, keep resident and privileged accounts separate. Do not convert an account with resident reports to a privileged role. Confirm that policy before implementation.

### Sign-in and accountability

| Table | Columns | Rules |
| --- | --- | --- |
| `sessions` | `id uuid PK`, `user_id uuid FK users`, `token_digest bytea UQ`, `created_at timestamptz`, `last_seen_at timestamptz`, `expires_at timestamptz`, `revoked_at timestamptz?` | Check idle and absolute expiry on the server. Revoke on sign-out. Revoke all affected sessions on password reset, suspension, role or membership change. |
| `invitations` | `id uuid PK`, `email text`, `role_code text FK roles`, `team_id uuid? FK teams`, `invited_by uuid FK users`, `token_digest bytea UQ`, `created_at timestamptz`, `expires_at timestamptz`, `accepted_at timestamptz?`, `revoked_at timestamptz?` | Staff invitations require a team. Administrator invitations exclude a team. No resident invitations. Reject expired, revoked, mismatched or reused invitations. |
| `account_tokens` | `id uuid PK`, `user_id uuid FK users`, `purpose text`, `token_digest bytea UQ`, `created_at timestamptz`, `expires_at timestamptz`, `used_at timestamptz?`, `revoked_at timestamptz?` | Purpose is `verify_email` or `reset_password`. Bind to the user and purpose. Consume once in the same transaction as the account change. Revoke on address change. |
| `auth_factors` | `id uuid PK`, `user_id uuid FK users`, `provider_ref text UQ`, `verified_at timestamptz?`, `revoked_at timestamptz?` | Proposed reference to a factor managed by the chosen authentication service. Staff and administrators must complete a verified second factor before a privileged session starts. Provider and recovery method remain open. |
| `audit_logs` | `id uuid PK`, `actor_kind text`, `actor_user_id uuid? FK users`, `action text`, `target_kind text`, `target_id uuid?`, `result text`, `created_at timestamptz` | Append only. Require an actor ID for `user` and none for `guest`, `system` or `unknown`. Use internal target IDs and controlled action and outcome values. Restrict reads to authorized administrators. |

Use a maintained password library following [OWASP password storage guidance](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). Store only verification digests for random secrets. Never put raw credentials, tracking codes, complaint text or contact details into audit events. Expiry must follow creation. Serialize administrator changes so concurrent requests cannot remove the last active administrator. Require fresh authentication for privileged changes. Log rejected attempts separately from rolled-back writes so the denial survives without saving the rejected change.

### Complaint and guest access

| Table | Columns | Rules |
| --- | --- | --- |
| `complaints` | `id uuid PK`, `access_kind text`, `owner_id uuid? FK users`, `tracking_reference text? UQ`, `category text`, `title text`, `description text`, `location text?`, `city text?`, `demo_area text?`, `status text`, `assigned_team_id uuid? FK teams`, `version bigint`, `created_at timestamptz` | Internal ID for staff and related tables. Start at version 1, status `Submitted`, no team. Positive version. Ownership is fixed at submission. |
| `guest_access` | `complaint_id uuid PK FK complaints`, `code_digest bytea UQ`, `issued_at timestamptz` | One row per guest report. Issue a unique unpredictable code and show it on the receipt. Never store the readable code. No recovery or automatic linking after registration. |

| Access kind | Owner | Tracking reference | Guest access row |
| --- | --- | --- | --- |
| `registered` | Signed-in resident | Required, unique, only a lookup reference | Forbidden |
| `guest` | Empty | Empty | Exactly one |

Use a row check for the two permitted owner and reference combinations. The guest primary key prevents duplicates. Use [deferred constraint triggers](https://www.postgresql.org/docs/current/sql-createtrigger.html) on both tables to check every affected complaint at transaction end, including after guest-row removal. Prevent changes to the access kind, owner and guest-to-complaint link. Reject blank registered references. Require the registered owner to be a resident. Create the complaint and its access record together. Neither an internal ID nor an account tracking reference grants access. Reject a wrong code without revealing whether a report exists.

After trimming, require 5–120 characters for titles, 20–3,000 for descriptions and at most 160 for an optional fictional landmark. Keep the four existing categories `Pothole`, `Street lighting`, `Other` and `Non Collection of Waste`. Only the last category receives the server-set city `Lahore` and area `Fictional Lahore Demo Area` in this pilot. Other new categories leave both fields null. Explicitly reject a missing city or area for the pilot category. Both fields are nullable, so an equality test alone could leave the result unknown.

### History and disputed resolutions

| Table | Columns | Rules |
| --- | --- | --- |
| `updates` | `id uuid PK`, `complaint_id uuid FK complaints`, `version bigint`, `status text`, `note text`, `actor_id uuid? FK users`, `created_at timestamptz` | Unique complaint and version pair. Only the initial Submitted event at version 1 has an empty actor. Keep all earlier events. |
| `assignments` | `id uuid PK`, `complaint_id uuid FK complaints`, `version bigint`, `previous_team_id uuid? FK teams`, `new_team_id uuid? FK teams`, `note text`, `actor_id uuid? FK users`, `created_at timestamptz` | Unique complaint and version pair. Initial version 1 has no actor or team. Later events require staff and a real change, including a claim or release. Compare nullable team IDs with `IS DISTINCT FROM` and match the previous team to the current assignment before saving. |
| `review_requests` | `resolution_id uuid PK FK updates`, `version bigint`, `requested_by uuid? FK users`, `retry_digest bytea UQ`, `note text`, `created_at timestamptz` | Only the latest eligible resolved event can receive a request. Match the owner for registered cases. For guest cases verify the code and leave the requester ID empty. Require 20–1,000 characters. |
| `review_decisions` | `resolution_id uuid PK FK review_requests`, `version bigint`, `decided_by uuid FK users`, `outcome text`, `note text`, `created_at timestamptz` | One staff decision per request. Allow only `Reopened` or `Not reopened`. Require a reason. |

Use 5–500 trimmed characters for staff notes, assignment reasons and decision explanations. A request without a decision is pending. Derive the pending queue by joining requests to their resolution events and excluding decided requests. Do not maintain a separate pending counter.

### How to reconstruct a timeline

Use the complaint version to order events within each report. A review’s `resolution_id` identifies the earlier **Resolved** update. Its own `version` identifies when the request or decision occurred. Derive the complaint through that update. Do not accept an unrelated complaint ID from the browser.

| Example action | Version | Rows appended |
| --- | --- | --- |
| Submit a guest report | 1 | Submitted update and initial unassigned event |
| Team claims it | 2 | Assignment with a reason |
| Begin review | 3 | In review update |
| Resolve | 4 | Resolved update |
| Guest requests review | 5 | Request linked to the version 4 update ID |
| Staff reopen | 6 | Decision linked to the same resolution and one In review update with the same actor and explanation |

If staff keep the complaint resolved at version 6, append only the decision. A later resolution has its own update ID. Never use the version number as a global case or resolution identifier.

## Consistency and permissions

- **Database rules.** Use primary keys, foreign keys, uniqueness and row checks as described above. Restrict deletion of referenced users, teams, complaints and history. Make workflow events append-only for application accounts. Cross-table rules need transaction checks or triggers. See [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) and [partial indexes](https://www.postgresql.org/docs/current/indexes-partial.html).
- **Concurrent changes.** In one transaction lock the complaint, recheck current authorization and expected version, append the event, update current state, record the audit event and increment the version once. A competing claim must refresh. Require the new version on every event in that change. Permit a shared version only for the initial event pair and the reopening pair above. Enforce this across tables in the write transaction. Verify the latest status and team match the complaint row before committing. A failed write leaves no partial history or version increment. For an authorized retry of an already saved request, match the original retry digest, report, resolution and explanation before checking the old version. Return the existing result without another write. Reject changed retry details. See [PostgreSQL row locks](https://www.postgresql.org/docs/current/explicit-locking.html).
- **Status changes.** Allow Submitted → In review, In review → In progress or Resolved, In progress → In review or Resolved, and Resolved → In review. A pending dispute blocks ordinary status changes. The [current SQLite demo](../backend/resolveai/demo.py) also allows an ordinary reopening to record a pending decision. The proposed portal instead requires an explicit decision from the assigned team under [ACCESS-05](authentication-and-access-requirements.md#complaint-access-and-accountability). Preserve historical decisions as recorded. Reopening adds an In review event with the decision explanation. Keeping resolved records only the decision. A handoff preserves pending reviews and history.
- **Visibility.** Scope all reads, totals and writes using the [permission matrix](authentication-and-access-requirements.md#proposed-permissions). Only limited intake fields appear before a team claims a report. Staff analytics cover their own team. Administrators see aggregates and restricted audit metadata. Exclude private credentials from every view.
- **Indexes.** Start with owner plus creation time, assigned team plus status and creation time, user plus session expiry, and audit target plus time. Use the history uniqueness indexes for ordered case timelines. Review query performance with representative fictional data before adding more.

## SQLite migration strategy

**Proposed default** Preserve older complaints in a restricted PostgreSQL schema named `legacy`. The portal database role has no access to it. New accounts and guest codes start in `portal` only. No automatic ownership claims, including by holders of old tracking numbers. Approve the legacy access policy before cutover.

**Continuity decision before migration.** Archiving alone removes live tracking and staff access for older reports, including open cases. Inventory unresolved complaints and pending reviews separately. Do not switch while any still require action unless the owner approves a documented continuity plan with an assigned reviewer and a way to complete follow-up. Otherwise finish them in the existing demo before the final snapshot. Never auto-close reports or silently discard requests to make counts match.

### Source and destination

Inspect the actual schema of the selected `demo-complaints.sqlite3` at migration time. Native and Docker storage may contain different records. Choose one authoritative source per run. Never combine them by matching case text. The following mapping is based on source code, not an inspection of private rows.

| SQLite object | Proposed archive destination | Preservation rule |
| --- | --- | --- |
| `complaints` | `legacy.complaints` | Keep the original tracking number as the restricted archive key, text fields, category, status, version, creation time, team, city and area. Preserve missing optional columns as null and record their absence. Never infer a Lahore pilot report. |
| `updates` | `legacy.updates` | Preserve integer event IDs, original tracking-number links, status, note and timestamp. |
| `assignments` | `legacy.assignments` | Preserve integer IDs, tracking-number links, prior and next team names, reasons and timestamps. Keep initial unassigned events. |
| `review_requests` | `legacy.review_requests` | Keep the resolution ID linked to its archived update, the original retry token, explanation and timestamp under restricted access. |
| `review_decisions` | `legacy.review_decisions` | Preserve the link to the archived request, outcome, reason and timestamp. Never invent staff identities. |
| `pending_requests` view | `legacy.pending_requests` view | Rebuild from archived requests without decisions. Compare the resulting resolution IDs. |

Mirror source column names, keys, uniqueness and foreign keys in the archive. In particular, retain the SQLite column names `assigned_team`, `previous_team` and `created_utc`. Do not impose the new event versions, actor IDs or membership rules on legacy rows. Use PostgreSQL `bigint` for SQLite integers and `text` for text, including original UTC timestamp strings for lossless comparison. Treat archived tracking numbers and retry tokens as confidential historical data, never active credentials. Keep backups and archive access separate from normal app credentials.

### Rehearsal, cutover and recovery

1. **Inventory and protect.** Record the source location, schema, row counts, pending reviews and source fingerprint in a restricted migration manifest. Back up with a [consistent SQLite backup](https://www.sqlite.org/backup.html), run both [SQLite integrity and foreign-key checks](https://www.sqlite.org/pragma.html#pragma_integrity_check) on the backup, and prove it restores. Stop if either check fails. Fingerprint the completed backup used for the load, including a new fingerprint for the final snapshot. Never include the staff key, raw exports, secrets or database files in Git.
2. **Prepare a clean target.** After approval, use versioned migrations, proposed with Alembic, to create schemas, constraints, restricted roles and reference rows. Create the first administrator separately. Never convert the shared key into a user or password.
3. **Rehearse.** Load a protected copy into an isolated staging database in dependency order. Load complaints first, then updates and assignments, requests and decisions. Reject broken links, unexpected schema changes or duplicate keys. Use a fresh target for retries and record the source fingerprint to prevent double import.
4. **Reconcile.** Compare every source table’s counts, keys and field values privately against the archive. Check that portal complaint and guest tables received zero legacy rows. Check latest status, assignment chains, versions, resolution links, pending sets, Urdu text and nulls. Do not fabricate missing historical events. Stop on mismatches. Confirm portal accounts cannot query the archive and the NYC stores are unchanged.
5. **Switch only after approval.** Pause writes, take a final consistent backup, repeat the verified load and reconciliation in a clean archive, recheck open cases and pending reviews, disable old access routes and perform read-only smoke checks. Enable new writes only after sign-off. No simultaneous writing to both databases.
6. **Rollback.** Before accepting new portal writes, stop the new service and restore the verified SQLite source and original app configuration if checks fail. Confirm the old access policy may be restored before reopening the demo. After new writes, freeze changes and preserve both stores. Reconcile new activity under an approved recovery plan before reopening. SQLite alone cannot represent new accounts and ownership.

## Review checklist

- Confirm the proposed role limits, account recovery, guest code policy, archive access and retention with the project owner.
- Plan the [24 access scenarios](authentication-and-access-requirements.md#acceptance-scenarios-for-future-implementation) plus database checks for duplicate guest rows, missing owners, concurrent team claims, repeated decisions and rollback after a failed import.
- Test a rehearsal with synthetic fixtures first, including Urdu, identical complaints, multiple resolution cycles and a pending handoff. Record results separately. No migration tests have run as part of this design.
