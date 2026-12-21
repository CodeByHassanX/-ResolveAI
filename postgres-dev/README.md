# PostgreSQL development environment

This optional environment is separate from the [SQLite application](../README.md). Docker runs an empty database for development. FastAPI still uses SQLite. No SQLite files, demo staff keys or NYC data are mounted here.

## Start and check

Run these commands in PowerShell from the repository root with Docker Desktop running. Use the explicit Compose file to target only the development project.

```powershell
docker compose -f postgres-dev/compose.yaml build tools
docker compose -f postgres-dev/compose.yaml up -d --wait db
docker compose -f postgres-dev/compose.yaml ps
docker compose -f postgres-dev/compose.yaml exec -T db psql -X -U postgres -d resolveai_dev -f /docker-entrypoint-initdb.d/20-permissions.sql
docker compose -f postgres-dev/compose.yaml run --rm --no-deps migrator
docker compose -f postgres-dev/compose.yaml run --rm --no-deps appcheck
docker compose -f postgres-dev/compose.yaml run --rm --no-deps tools
```

Build the shared client image first. A new cluster runs [permissions.sql](permissions.sql) automatically. The explicit administrator command upgrades an existing development cluster and can be repeated without rotating passwords. It creates missing logins and the empty portal schema, restricts privileges on the database and public schema, and sets each login's search path. Run it only in this dedicated project.

The last three commands run [check.py](check.py) separately with each login. Each client verifies its expected credential mount, connected role, default schema and portal ownership. Expect restricted permissions, successful Urdu text checks and zero application tables. The migrator also checks for applied revisions in `portal`. Update these expectations before introducing migrations.

## Database permissions

| Login | Allowed work in resolveai_dev |
| --- | --- |
| postgres | Administer this cluster through the database container. Never use for application traffic. |
| resolveai_migrator | Own the portal schema and manage its objects through Alembic. |
| resolveai_app | Use the portal schema. Future migrations must explicitly grant access to approved tables and columns. |
| developer | Run temporary model tests. No access to portal objects. |

None of the three client roles can create schemas or write to the public schema. Among these clients only the developer can create temporary tables. App queries should name the schema explicitly, for example `portal.teams`. Future migrations should grant only required operations and keep membership history, sensitive columns and Alembic metadata protected. Application authorization must still check the individual resident or staff member. The app login is a test client only. FastAPI still uses SQLite.

Test the boundaries using the database container's local administrator connection. The [permission test](test_permissions.sql) switches roles inside one transaction, verifies new objects are private, grants access to example columns and checks that unauthorized operations fail. It rolls back all objects and grants. The second command verifies the database is still empty.

```powershell
Get-Content -Raw postgres-dev/test_permissions.sql | docker compose -f postgres-dev/compose.yaml exec -T db psql -X -U postgres -d resolveai_dev
docker compose -f postgres-dev/compose.yaml run --rm --no-deps migrator
```

To inspect the [Alembic environment](alembic/env.py) without applying a migration, run the following while the database is healthy.

```powershell
docker compose -f postgres-dev/compose.yaml run --rm --no-deps migrator alembic current --verbose
docker compose -f postgres-dev/compose.yaml run --rm --no-deps migrator alembic heads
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

## Test the four proposed tables

From the repository root, with Docker Desktop and Python 3.11 available, build the tools image and run the standalone suite. The existing development database can stay stopped.

```powershell
docker compose -f postgres-dev/compose.yaml build tools
python postgres-dev/test_table_permissions.py -v
```

The [runner](test_table_permissions.py) uses the tools image to generate table definitions from the current models. A separate PostgreSQL 17 container runs the role setup scripts and loads the [test fixture](table_permissions_fixture.sql). The fixture includes fictional rows, proposed read permissions and a mock version table. Never load it into the development database.

The server has no external network or published port. Its database and random passwords live in memory. The three logins connect over loopback inside that container. Ordinary tables let the separate connections see the same objects. The runner stops the server and checks its removal during cleanup, including after assertion failures.

The fixture checks the disposable server marker, database and login before inserting records. This guards against accidental use and does not replace access controls. Setup runs in one transaction. Denied queries run in separate transactions so an unexpected write cannot affect later tests. The future-object check removes its sample column and function after use.

Expect five passing tests, a removal message and `OK`. A failed setup or cleanup also fails the run. See [results and limitations](../docs/database-permissions.md#disposable-test-results). This suite is separate from the single-table rollback check above and runs no Alembic migration.

## Test startup safeguards

With Docker Desktop and Python 3.11 installed, run the following from the project root.

```powershell
python postgres-dev/test_setup.py -v
```

The [tests](test_setup.py) inspect the Compose settings and exercise the credential setup command with disposable files in memory. They check client isolation, file permissions, upgrades, reuse at restart and rejection of missing, malformed or duplicate passwords. They do not connect to the live database or mount its volumes.

## Stop safely

```powershell
docker compose -f postgres-dev/compose.yaml stop db
```

Restart with the same `up` command above. Keep the project name and all five volumes together. Do not remove volumes to troubleshoot a login failure.

## How it works

- [Compose](compose.yaml) creates project `resolveai-pgdev` on an internal network. Only containers on that network use `db:5432`. No database port is published on the host.
- The startup service stores passwords in four private Docker volumes. PostgreSQL reads all four. Each client mounts only its own credential read-only. Docker administrators can access volumes. Never print, export or commit them.
- PostgreSQL stores the cluster in `pgdata`. The [initialization script](init-role.sql) creates the developer account. On the first upgrade, the credentials service adds the migrator and app files and records a marker in the admin volume. Missing credentials after that stop startup. Replacing a password file does not rotate an existing database login.
- [SQLAlchemy and Psycopg](connection.py) target only `resolveai_dev`. Direct dependencies are pinned in [requirements.txt](requirements.txt).
- If startup fails, check `docker compose -f postgres-dev/compose.yaml ps -a`. An exited credentials container with code 0 is normal. If an existing cluster is missing a password file, startup stops. Restore the matching secret volume before retrying. The health check tests server readiness. Run the connection check to verify the login and permissions.

## Verification record

On 19 December 2026 the local PostgreSQL 17.12 environment passed package, connection, Unicode and empty-schema checks after a stop and restart. Alembic reported no local or applied revisions. The existing frontend and API retained their container IDs. Both original demo reports were still readable through the tracking API. Both isolation and credential lifecycle tests passed. No private report details or keys are recorded here.

On 20 December 2026 all three client logins, two startup tests and eleven model tests passed. The app could read and update approved sample fields. PostgreSQL rejected thirteen unauthorized app operations, including changing an ID and running a private function. The probe rolled back, leaving zero application tables and no Alembic revisions. Review grants for the first four tables against the [database design](../docs/database-design.md) before migration.
