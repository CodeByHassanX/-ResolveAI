# PostgreSQL development environment

This optional environment is separate from the [SQLite application](../README.md). Docker runs an empty database for development. FastAPI still uses SQLite. No complaint records, application credentials or NYC data are mounted here.

## Start and check

Run these commands in PowerShell from the repository root with Docker Desktop running. Use the explicit Compose file to target only the development project.

```powershell
docker compose -f postgres-dev/compose.yaml build tools
docker compose -f postgres-dev/compose.yaml up -d --wait db
docker compose -f postgres-dev/compose.yaml ps
docker compose -f postgres-dev/compose.yaml run --rm --no-deps tools
```

The first command is needed on a new checkout and after changes to the tools. The last command runs [check.py](check.py). Expect a non-admin connection with permission to use and create objects in the development public schema, a successful Urdu text round trip and zero user tables or revisions. The check deliberately fails if application tables or revisions appear. Revise that expectation when schema work is approved.

To inspect the [Alembic environment](alembic/env.py) without applying a migration, run the following while the database is healthy.

```powershell
docker compose -f postgres-dev/compose.yaml run --rm --no-deps tools alembic current --verbose
docker compose -f postgres-dev/compose.yaml run --rm --no-deps tools alembic heads
```

An empty revision list is expected. The tools image includes the models, Alembic’s template and an empty versions directory. Alembic can read the model metadata. No revision or permanent application table has been created.

## Test the account and team models

After building the tools and starting the development database above, run these commands from the repository root.

```powershell
docker compose -f postgres-dev/compose.yaml run --rm --no-deps tools python -m unittest -v test_models
docker compose -f postgres-dev/compose.yaml run --rm --no-deps tools
```

The [eleven integration tests](test_models.py) map the proposed `portal` schema to PostgreSQL’s connection-local `pg_temp` schema. They check that all four tables are temporary, use fictional accounts and roll back the transaction before closing the connection. The second command independently checks for zero user tables and no revisions. Neither command uses SQLite.

| [Model](models.py) | Purpose |
| --- | --- |
| Role | Defines the three permitted account roles. Guests have no account role. |
| User | Stores a unique normalized email, a password hash and verification and suspension times. The default role is resident. |
| Team | Identifies a team by a unique nonblank name and records whether it is active. |
| TeamMembership | Links a staff member to a team and records the granting administrator and start and end times. |

For a transfer, end the current membership and flush that change before adding the new one in the same transaction. A PostgreSQL partial unique index prevents two open memberships for one staff member. Foreign keys protect referenced records.

Before changing a staff member's role, end their open membership and flush the change in the same transaction. The ORM checks the stored end date so a session with outdated data cannot replace it. The regression test simulates a separate update within one connection. Suspending an account preserves its membership history. Future access checks must deny suspended accounts even if a membership remains open.

Normal SQLAlchemy ORM writes check account roles, verification, suspension and team availability when granting membership. They also prevent deleting or rewriting past memberships. Bulk writes and direct SQL bypass these ORM checks. Future application code must check the signed-in actor and current access on every request. No login, password hashing workflow or public registration is connected yet. Test hash values are placeholders.

## Test startup safeguards

With Docker Desktop and Python 3.11 installed, run the following from the project root.

```powershell
python postgres-dev/test_setup.py -v
```

The [tests](test_setup.py) inspect the Compose settings and exercise the credential setup command with disposable files in memory. They check file permissions, reuse at restart and the missing-password case. They do not connect to the live database or mount its volumes.

## Stop safely

```powershell
docker compose -f postgres-dev/compose.yaml stop db
```

Restart with the same `up` command above. Keep the project name and all three volumes together. Do not remove volumes to troubleshoot a login failure.

## How it works

- [Compose](compose.yaml) creates project `resolveai-pgdev` on an internal network. Only containers on that network use `db:5432`. No database port is published on the host.
- The startup credentials service generates separate random passwords in Docker volumes `admin_secret` and `dev_secret`. It exits after checking them. On subsequent starts it reuses the files. The database process can read both files. The tools group can read only the developer file. The startup service inspects the cluster volume read-only for its initialization marker. Docker administrators can access these volumes. Never print, export or commit them.
- PostgreSQL stores its cluster in `pgdata`. The [initialization script](init-role.sql) creates a developer login on first initialization only. It can create objects in the development database’s public schema and cannot administer the server. Replacing a password file alone does not change an existing database role.
- [SQLAlchemy and Psycopg](connection.py) connect only to `resolveai_dev` as `developer`. The tools have no administrator password mount. Direct dependencies are pinned in [requirements.txt](requirements.txt).
- If startup fails, check `docker compose -f postgres-dev/compose.yaml ps -a`. An exited credentials container with code 0 is normal. If an existing cluster is missing a password file, startup stops. Restore the matching secret volume before retrying. The health check tests server readiness. Run the connection check to verify the login and permissions.

## Verification record

On 19 December 2026 the local PostgreSQL 17.12 environment passed package, connection, Unicode and empty-schema checks after a stop and restart. Alembic reported no local or applied revisions. The existing frontend and API retained their container IDs. Both original demo reports were still readable through the tracking API. Both isolation and credential lifecycle tests passed. No private report details or keys are recorded here.

The remaining [database design](../docs/database-design.md), permanent schema and application integration still require review. The development login currently has public-schema permissions. Plan ownership and permissions for the proposed `portal` schema before any migration.
