# First PostgreSQL migration plan

**Draft for approval · 21 December 2026**

No revision has been created or applied. The working application continues to use SQLite.

## Scope

The first revision would create the account and team structure in the existing `portal` schema. It would leave complaints, logins, authentication and traffic on their current paths. It would copy no SQLite data and provision no user accounts.

## Proposed upgrade order

Use `resolveai_migrator` in an empty, disposable `resolveai_dev` database first. Confirm it owns `portal`, the role setup has run and there are no existing application tables or applied revisions. Alembic manages its own `portal.alembic_version` table.

| Order | Table | Checks to preserve from the [models](../postgres-dev/models.py) |
| --- | --- | --- |
| 1 | `roles` | Use code as the primary key. Seed exactly resident, staff and administrator. |
| 2 | `users` | Reference roles. Require a unique normalized email and nonblank password hash. Verification and suspension times start empty. |
| 3 | `teams` | Require a unique, trimmed, nonblank name. Default to active. |
| 4 | `team_memberships` | Reference the staff member, team and granting user. Block self-grants and invalid end times. Preserve the partial unique index limiting each user to one open membership. |

Preserve database-generated UUIDs and timezone-aware creation and start times. The resident default is currently supplied by SQLAlchemy. A direct insert must specify a role. ORM checks for administrator eligibility and membership history do not become database constraints automatically.

## Decisions before approval

- Recommend seeding only the three roles. Add the four proposed demo teams separately so fictional setup data stays optional.
- Grant the app read access only to `roles.code` and `teams.id`, `teams.name`, `teams.active`. Confirm whether the backend may see inactive teams. If it may not, revise the read design before granting access.
- Keep all app writes and protected account reads closed. Review [protected operations](database-permissions.md#protected-columns-and-permitted-workflows) before enabling them.

## Rehearsal and rollback

1. After approval, draft a revision and inspect the generated SQL. Check all 18 model columns, four foreign keys, constraints, defaults, partial index, grants and seed rows. Reject unexpected changes outside the approved scope.
2. Build a separate rehearsal setup that runs the actual revision in a fresh disposable container. The current test runner creates tables and grants itself, so running it unchanged would conceal missing migration steps. Skip its model-generated tables and entire SQL fixture. Verify the revision ID, role seeds and ownership before adding only the fictional test records.
3. Reuse the assertions in [DB-01 through DB-05](database-permissions.md#security-test-scenarios) against the real grants. As the owner, verify that a self-grant, a second open membership and an end before the start each fail for the expected constraint. Check that a second upgrade to the same revision changes nothing.
4. In a separate disposable rehearsal, downgrade in reverse table order. Confirm the four application tables are gone, no revision is applied and the schema and logins remain. Upgrade again and repeat the checks.
5. Stop on any mismatch. Preserve the test report and discard the disposable environment. Obtain separate approval before applying the revision to persistent development storage. A downgrade drops data and must never serve as a recovery plan for populated tables.
