# Database permissions for accounts and teams

**Status** Reviewed proposal, pending approval · **Scope** Four tables in the PostgreSQL `portal` schema · **Date** 2026-12-20

The [development environment](../postgres-dev/README.md#database-permissions) has separate logins and an empty schema. Five automated checks verified the proposed grants in a separate disposable database. No permanent tables or table grants were created in development. FastAPI still uses SQLite.

This proposal follows the [SQLAlchemy models](../postgres-dev/models.py), [database design](database-design.md#accounts-roles-and-teams) and [access requirements](authentication-and-access-requirements.md#proposed-permissions). The pilot policies still need review.

## Direct database permissions

PostgreSQL sees a database login. FastAPI must also identify the person behind each request. For example, a signed-in administrator can request a team transfer. Giving the shared app login unrestricted permission to edit memberships would also let a faulty request rewrite old assignments.

| Database identity | Proposed access to these four tables |
| --- | --- |
| `postgres` | Cluster administration and recovery only. Never use for application requests. |
| `resolveai_migrator` | Owns the schema and would own the proposed tables. Can create, alter, drop, grant and manage data as owner. Use only for reviewed migrations and seed data. |
| `resolveai_app` | Schema usage and only the direct permissions below. No schema creation, ownership or grant options. |
| `developer` | Temporary test objects only. No access to the four tables. |
| `PUBLIC` | No portal access. Guests and signed-in people receive no PostgreSQL credentials. |

### Initial grants for resolveai_app

| Table | SELECT | INSERT | UPDATE | DELETE |
| --- | --- | --- | --- | --- |
| `portal.roles` | `code` only | Deny | Deny | Deny |
| `portal.users` | Deny | Deny | Deny | Deny |
| `portal.teams` | `id`, `name`, `active` only | Deny | Deny | Deny |
| `portal.team_memberships` | Deny | Deny | Deny | Deny |

Grant reads by column, including on `roles`, so future columns stay private. The app can read **all rows** of the listed reference columns, including inactive teams. FastAPI must filter what each person sees. No direct access to `teams.created_at`, Alembic's version table, sequences or unlisted objects. Deny `TRUNCATE`, `REFERENCES`, `TRIGGER`, `MAINTAIN` and structural changes on all four tables. Grant no execution rights on portal functions in this first step. These restrictions apply to the application login, including during administrator requests.

These grants support reference lookups only. A normal ORM query loading every team column would fail. Select the approved columns explicitly. Existing model tests run as the owner of temporary objects and cannot demonstrate runtime access. See [PostgreSQL column grants](https://www.postgresql.org/docs/17/sql-grant.html).

## Protected columns and permitted workflows

The following are **future operations**. Keep them closed until their authorization and database checks exist. Use narrowly scoped operations for protected reads and writes. Never grant a general-purpose editor to the shared login.

| Table and columns | Who can request the action and what can change |
| --- | --- |
| `roles.code` | Seed only `resident`, `staff` and `administrator` through a migration. Guests have no role row. No runtime changes. |
| `users.id`, `created_at` | Database generates both on creation. Immutable. Use the signed-in account ID for self-service after verification. |
| `users.email` | Accept a normalized, unique address at registration or through a matching invitation. Only the account holder can see their own address in a profile. Authentication can look up one address internally. No email change or directory export in this proposal. |
| `users.password_hash` | Authentication alone may store a salted hash, verify one account and replace the hash after verified recovery. Never return the hash to a browser, administrator or log. Invalidate prior sessions on reset. |
| `users.role_code` | Registration forces `resident`. Only the designated project owner may provision the first administrator through controlled setup. For later privileged accounts, verify the identity and require an unexpired, unrevoked, single-use invitation bound to the email, role and applicable team. An administrator may change another eligible privileged account's role with fresh authentication. End open staff membership first. Keep resident accounts separate. |
| `users.verified_at`, `disabled_at` | Verification sets the first timestamp after proof. An administrator can suspend another account or restore it by clearing the second timestamp. Administrators cannot change their own privileges or disable themselves. Keep at least one active administrator even when requests overlap. |
| `teams.id`, `created_at`, `name`, `active` | Generate ID and creation time once. An administrator may create a team with a unique nonblank name, rename it or change its active flag. Block deactivation while reports remain assigned. Retain the row. |
| `team_memberships.id`, `user_id`, `team_id`, `granted_by`, `started_at` | A verified, enabled administrator selects verified, enabled staff and an active team. Derive the grantor from the authenticated actor. Generate ID and start time on the server. All five values are immutable. |
| `team_memberships.ended_at` | Start empty. An authorized administrator may end an open membership once, using server time later than its start. Never clear or replace an end time. Allow at most one open membership per staff member. A transfer ends one row and creates another in one transaction. Suspension blocks access without rewriting the membership. |

### Request boundaries

- **Guest** — No account or team records. A guest tracking code grants access only to its corresponding complaint workflow.
- **Resident** — Read own profile only (`id`, `email`, `role_code`, `verified_at`, `created_at`). No staff directory, role changes or team controls.
- **Staff** — Read own profile and current team ID and name. For complaint handoffs, show only active destinations with eligible staff. No other member's history. Check account status, current membership and team activity on every protected action.
- **Administrator** — For access management, read account ID, role, verification and suspension status, team reference fields and membership history. No password hashes, contact directory or automatic complaint access. Require fresh authentication for privileged changes.

### Enforcement before enabling protected operations

1. For signed-in actions, verify the session, action and target on the server. Require a second factor for privileged accounts and fresh authentication for invitations, role changes, team changes and suspensions. Reject requests that supply a grantor or override the acting identity. Derive the actor from the verified session. A shared database login alone cannot prove who approved an action.
2. Define how the database verifies trusted actor context before granting any protected operation. One option is a separate database function for each operation. If functions run with owner privileges, limit that owner to the necessary actions, use only trusted schemas with `pg_temp` last in the search path, and restrict execution to approved callers at creation. A function that accepts an unchecked actor ID cannot establish identity. Review the [PostgreSQL function safety guidance](https://www.postgresql.org/docs/17/sql-createfunction.html#SQL-CREATEFUNCTION-SECURITY). Keep authentication secrets inside a dedicated authentication boundary.
3. Enforce history and eligibility rules in the database as well as the ORM. Serialize competing administrator and membership changes. Recheck the current row before saving. Reject the whole transfer if either part fails.
4. Invalidate affected sessions on role, team or suspension changes. Record actor, action, target, time and outcome without credentials or complaint text. Invitations, sessions, audit records and complaint ownership require additional components beyond these four tables.

## Security test scenarios

**DB-01 through DB-05 passed in isolation. API-01 through API-07 remain planned.** Database tests verify the shared login's permissions. Testing the permissions of individual residents, staff and administrators requires authenticated FastAPI endpoints.

| ID | Test | Expected result |
| --- | --- | --- |
| DB-01 | Connect separately as migrator, app and developer. Inspect ownership, effective privileges and inherited access. | Migrator owns the objects. App matches the matrix exactly. Developer and PUBLIC have no portal table access. |
| DB-02 | As app, read role codes and team ID, name and active status. Try reading team creation time, user IDs, hashes, memberships and migration metadata. | Only the listed role and team columns can be read. A query for all team columns fails. |
| DB-03 | As app, try insert, update, delete, truncate and structural changes on every table. Try granting access to another login. | No data, structure or effective privileges change. |
| DB-04 | Add a fictional column and function as migrator in a disposable fixture. Try reading the column and executing the function as app. | Both remain private until explicitly approved. |
| DB-05 | As the app login, try direct writes outside the ORM to promote a user, alter a grantor, delete a membership or reopen an ended row. | PostgreSQL denies every attempt by the app login. |
| API-01 | Register normally, then submit a forged administrator role or verification time. | Normal registration creates an unverified resident. Forged fields never confer privileges. |
| API-02 | Read one's own profile, substitute another user's ID, then repeat with a guest code. | Only the owner's permitted fields are returned. No hash appears in responses or logs. |
| API-03 | Attempt self-promotion, use an expired invitation or skip the second factor. Race two attempts to disable the last two administrators. | Invalid requests fail. At least one active administrator remains. |
| API-04 | Create and rename a team as administrator. Repeat as staff. Try deactivating a team with assigned complaints. | Only valid administrator operations succeed. Open assignments remain intact. |
| API-05 | Transfer staff between teams, then repeat with an inactive destination or forged grantor. | Successful transfer preserves the old row and records the actual actor. Invalid transfers leave the original membership intact. |
| API-06 | Race two transfers from the same membership. Retry the original transfer after it ends. Attempt to overwrite its end time. | One transfer succeeds. At most one membership stays open. The recorded end time cannot change. |
| API-07 | Suspend a staff member or change their team, then retry with their old session. | Prior access fails immediately. Historical memberships remain available to authorized administrators. |

The [isolated team pilot](inactive-team-permissions.md) retains backend visibility of inactive team names. Approve the restricted profile fields and settle the trusted actor design before enabling protected operations. Review the first migration separately. This document authorizes no database change.

## Disposable test results

On 20 December 2026 the [automated suite](../postgres-dev/test_table_permissions.py) ran against PostgreSQL 17.12 with fictional records and proposed grants. Each login connected separately to the same disposable database. The four tables came from the SQLAlchemy models. The migration metadata table was a stand-in created solely for this test.

| Scenario | Result | Observed behavior |
| --- | --- | --- |
| DB-01 | Pass | The migrator owned all five tables including the stand-in. Only the four approved column grants appeared. The developer could not read any application table. |
| DB-02 | Pass | Role codes and the three approved team fields were readable. PostgreSQL denied all six restricted queries. |
| DB-03 | Pass | PostgreSQL blocked six write or structural operations on each of four tables. An attempted grant left the developer without access to role codes. |
| DB-04 | Pass | The owner could use a new column and function. The app could use neither. |
| DB-05 | Pass | Four direct changes failed. The staff role, granting administrator and recorded membership end time stayed unchanged. |

For forbidden queries the suite requires PostgreSQL error code `42501` (insufficient privilege). Missing tables and invalid statements fail the test. A grant attempt can produce a warning, so the suite checks the recipient's effective access afterward.

On 21 December 2026 all five tests passed again on PostgreSQL 17.12 with additional checks for schema ownership, exact schema grants and developer access to the mock version table. A separate review check omitted the disposable marker on a second test server. The fixture refused to load and the transaction rolled back, leaving zero portal tables. Both containers were removed.

Follow the [rerun instructions](../postgres-dev/README.md#test-the-four-proposed-tables). The [first migration rehearsal](first-migration-plan.md) subsequently verified DB-01 through DB-05 after both a fresh upgrade and a downgrade followed by reapplication. The [fixture](../postgres-dev/table_permissions_fixture.sql) now supplies only fictional rows. All grants and the version table come from the migration process.
