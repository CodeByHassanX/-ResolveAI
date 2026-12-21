# First PostgreSQL migration plan

> Historical rehearsal instructions. Development has since reached `0001_accounts_and_teams`. The source tree now includes [resident signup](resident-registration.md) at `0002_resident_signup`. Expect a pending revision on development. Do not use an upgrade to head or expect `alembic check` to pass at 0001 with the newer scripts.

**Disposable rehearsal · 21 December 2026**

Revision [0001_accounts_and_teams](../postgres-dev/alembic/versions/0001_accounts_and_teams.py) was rehearsed on disposable databases before the development upgrade. Complaints continue to use SQLite.

## Scope

The first revision creates the account and team structure in the existing `portal` schema. It leaves complaints, logins, authentication and traffic on their current paths. It copies no SQLite data and provisions no user accounts.

## Upgrade order

Use `resolveai_migrator` in an empty, disposable `resolveai_dev` database first. Confirm it owns `portal`, the role setup has run and there are no existing application tables or applied revisions. Alembic manages its own `portal.alembic_version` table.

| Order | Table | Checks to preserve from the [models](../postgres-dev/models.py) |
| --- | --- | --- |
| 1 | `roles` | Use code as the primary key. Seed exactly resident, staff and administrator. |
| 2 | `users` | Reference roles. Require a unique normalized email and nonblank password hash. Verification and suspension times start empty. |
| 3 | `teams` | Require a unique, trimmed, nonblank name. Default to active. |
| 4 | `team_memberships` | Reference the staff member, team and granting user. Block self-grants and invalid end times. Preserve the partial unique index limiting each user to one open membership. |

Preserve database-generated UUIDs and timezone-aware creation and start times. The resident default is currently supplied by SQLAlchemy. A direct insert must specify a role. ORM checks for administrator eligibility and membership history do not become database constraints automatically.

## Decisions before persistent use

- The revision seeds only the three roles. Add the four proposed demo teams separately so fictional setup data stays optional.
- The app receives read access only to `roles.code` and `teams.id`, `teams.name`, `teams.active`. The [isolated team pilot](inactive-team-permissions.md) retains backend visibility of inactive teams for administration and history. Verify server-side filtering before live use.
- Keep all app writes and protected account reads closed. Review [protected operations](database-permissions.md#protected-columns-and-permitted-workflows) before enabling them.

## Development readiness and checks

**21 December 2026** — Verified project `resolveai-pgdev`, service `db`, internal endpoint `db:5432`, database `resolveai_dev`, schema `portal` and owner `resolveai_migrator`. PostgreSQL 17.12 had zero user tables and no applied revision. The only local head was `0001_accounts_and_teams`. Its packaged file matched the workspace. All three login checks passed. The server was returned to its original stopped state.

The [SQLite restore rehearsal](sqlite-backup-inventory.md#recovery-rehearsal-on-21-december-2026) covers the separate demo. This first PostgreSQL change would create empty account and team tables with three reference roles. It does not move complaints. Before any persistent change, reconfirm the empty target and retain a private, restorable copy of the PostgreSQL configuration, role grants and matching credential volumes. Keep these outside Git. Stop and reassess if any application data or unexpected revision appears.

### After an approved first upgrade only

Rebuild the tools image with `docker compose -f postgres-dev/compose.yaml build tools` and run these read-only checks from the repository root against the running development service, before creating any accounts or teams. None of these commands applies a revision.

```powershell
docker compose -f postgres-dev/compose.yaml run --rm --no-deps migrator alembic current --verbose
docker compose -f postgres-dev/compose.yaml run --rm --no-deps migrator python check.py migrator --after-first
```

Expect the exact revision above, four application tables plus Alembic metadata owned by the migrator, three role codes, empty user, team and membership tables, only the approved schema and column grants, restricted app and developer privileges and the unique open-membership index. The disposable suite checks model alignment at 0001 while 0002 is pending. The ordinary preflight command expects an empty database and should no longer be used after upgrading.

If a check fails, stop before enabling writes. Inspect the revision and schema, keep SQLite serving the demo, and preserve the PostgreSQL state for review. Do not automatically downgrade, remove volumes or restore SQLite over PostgreSQL.

## Rehearsal and rollback

**21 December 2026** — All 19 tests passed on PostgreSQL 17.12 in 113.223 seconds. All three disposable servers were removed. The readiness rehearsal used a separate server from the two upgrade paths. The checker rejected the pending revision, excess schema creation rights, unauthorized email access, a missing staff role, an unexpected team and a missing unique index. It accepted the correct state before and after restoring the grants and records. The checker itself uses a read-only transaction. Only the test harness introduces the faults.

Run the [disposable suite](../postgres-dev/README.md#test-the-four-proposed-tables) after rebuilding the tools image. The runner never targets the Compose database.

1. Verify the empty starting state. Upgrade using Alembic and confirm the revision ID, three role seeds and zero users, teams and memberships. Only then load fictional rows.
2. In a second isolated database, upgrade, downgrade to base and verify that only the empty Alembic version table remains in `portal`. Reapply the revision.
3. On both paths check [DB-01 through DB-05](database-permissions.md#security-test-scenarios), schema alignment and rejection of self-grants, invalid end times and a second open membership. Also reject invalid role codes, unnormalized email addresses, blank password hashes and untrimmed team names. Repeat the upgrade and compare the revision, role seeds, IDs, timestamps and assignment details.
4. Stop on any failure. Discard the disposable environments and review results before considering a persistent upgrade.

Alembic uses a session-specific search path so it consistently treats `portal` as an explicit schema. Schema comparison is limited to that schema. Permission tests and constraint checks supplement Alembic's model comparison.

**Rollback is destructive.** The downgrade removes memberships, teams, users and roles in dependency order. It preserves the schema and database logins. Reapplying recreates the structure and seed roles. It cannot recover records from dropped tables. A persistent deployment requires separate approval and a verified backup and restore plan.
