"""Read-only verification for the initial, empty development database."""
import argparse
from pathlib import Path

from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import text

from connection import LOGINS, development_engine


def check(account):
    if Path("/admin/password").exists():
        raise RuntimeError("Administrator credentials must not be mounted in tools")
    scripts = ScriptDirectory.from_config(Config("alembic.ini"))
    if not Path(scripts.dir, "script.py.mako").is_file():
        raise RuntimeError("Missing Alembic revision template")
    mounted = [key for key in LOGINS if Path(f"/{key}/password").is_file()]
    if mounted != [account]:
        raise RuntimeError("Expected only the credential for the requested account")
    with development_engine(account).connect() as db:
        db.execute(text("SET TRANSACTION READ ONLY"))
        name, role, version, privileged, *access = db.execute(text("""
            SELECT current_database(), current_user, current_setting('server_version'),
                   rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls,
                   has_database_privilege(current_database(), 'CREATE'),
                   has_database_privilege(current_database(), 'TEMP'),
                   has_schema_privilege('public', 'USAGE,CREATE'),
                   has_schema_privilege('portal', 'USAGE'),
                   has_schema_privilege('portal', 'CREATE'),
                   EXISTS (SELECT FROM pg_auth_members WHERE member = pg_roles.oid),
                   (SELECT pg_get_userbyid(nspowner) FROM pg_namespace WHERE nspname = 'portal'),
                   current_schema()
            FROM pg_roles WHERE rolname = current_user
        """)).one()
        expected = [False, account == "developer", False, account != "developer",
                    account == "migrator", False, "resolveai_migrator",
                    "portal" if account == "migrator" else "pg_catalog"]
        if (name, role) != ("resolveai_dev", LOGINS[account]) or privileged or access != expected:
            raise RuntimeError("Unexpected database or role permissions")
        print(f"PostgreSQL {version}, database {name}, role {role} (non-admin)")
        if db.scalar(text("SELECT :label"), {"label": "لاہور"}) != "لاہور":
            raise RuntimeError("Urdu text did not round-trip")
        print("SQLAlchemy and Psycopg: Urdu round-trip passed")
        applied = ()
        if account == "migrator":
            applied = MigrationContext.configure(db, opts={"version_table_schema": "portal"}).get_current_heads()
        tables = db.scalar(text("""
            SELECT count(*) FROM pg_tables
            WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
              AND left(schemaname, 3) <> 'pg_'
        """))
        if applied or scripts.get_heads() != ["0001_accounts_and_teams"] or tables:
            raise RuntimeError("Expected an empty database with the first revision pending")
        print("Permission checks passed. First revision pending. User tables: 0.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("account", choices=LOGINS, nargs="?", default="developer")
    check(parser.parse_args().account)
