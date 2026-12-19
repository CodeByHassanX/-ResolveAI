"""Read-only verification for the initial, empty development database."""
from pathlib import Path

from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import text

from connection import development_engine


def check():
    if Path("/admin/password").exists():
        raise RuntimeError("Administrator credentials must not be mounted in tools")
    scripts = ScriptDirectory.from_config(Config("alembic.ini"))
    if not Path(scripts.dir, "script.py.mako").is_file():
        raise RuntimeError("Missing Alembic revision template")
    with development_engine().connect() as db:
        db.execute(text("SET TRANSACTION READ ONLY"))
        name, role, version, privileged, can_create = db.execute(text("""
            SELECT current_database(), current_user, current_setting('server_version'),
                   rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls,
                   has_schema_privilege(current_user, 'public', 'USAGE')
                   AND has_schema_privilege(current_user, 'public', 'CREATE')
            FROM pg_roles WHERE rolname = current_user
        """)).one()
        if (name, role) != ("resolveai_dev", "developer") or privileged or not can_create:
            raise RuntimeError("Unexpected database or role permissions")
        print(f"PostgreSQL {version}, database {name}, role {role} (non-admin)")
        if db.scalar(text("SELECT :label"), {"label": "لاہور"}) != "لاہور":
            raise RuntimeError("Urdu text did not round-trip")
        print("SQLAlchemy and Psycopg: Urdu round-trip passed")
        applied = MigrationContext.configure(db).get_current_heads()
        tables = db.scalar(text("""
            SELECT count(*) FROM pg_tables
            WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
              AND left(schemaname, 3) <> 'pg_'
        """))
        if applied or scripts.get_heads() or tables:
            raise RuntimeError("Expected a fresh database and an empty revision directory")
        print("Alembic: no revisions defined or applied. User tables: 0.")


if __name__ == "__main__":
    check()
