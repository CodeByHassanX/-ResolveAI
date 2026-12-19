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

An empty revision list is expected. The image includes Alembic’s template and the empty versions directory. The tools container is read-only and temporary. No models, revision generation workflow or schema migrations are enabled for this phase.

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

The [database design](../docs/database-design.md) remains a proposal. Migration and account implementation require separate decisions.
