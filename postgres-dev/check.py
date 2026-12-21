"""Read-only verification before or immediately after the first revision."""
import argparse
from pathlib import Path

from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import text

from connection import LOGINS, development_engine


REVISION = "0001_accounts_and_teams"


def check_first_revision(db):
    schema_grants = db.execute(text("""
        SELECT pg_get_userbyid(a.grantee), a.privilege_type, a.is_grantable
        FROM pg_namespace n, LATERAL aclexplode(n.nspacl) a
        WHERE n.nspname = 'portal' AND a.grantee <> n.nspowner
    """)).all()
    if schema_grants != [(LOGINS["app"], "USAGE", False)]:
        raise RuntimeError("Unexpected portal schema permissions")
    clients = db.execute(text("""
        SELECT rolname FROM pg_roles r
        WHERE rolname IN ('developer', 'resolveai_app')
          AND rolcanlogin AND NOT (rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls)
          AND NOT EXISTS (SELECT FROM pg_auth_members WHERE member = r.oid)
          AND has_database_privilege(r.oid, current_database(), 'CONNECT')
          AND NOT has_database_privilege(r.oid, current_database(), 'CREATE')
          AND has_database_privilege(r.oid, current_database(), 'TEMP') = (rolname = 'developer')
          AND NOT has_schema_privilege(r.oid, 'public', 'USAGE,CREATE')
    """)).scalars().all()
    if set(clients) != {LOGINS["app"], LOGINS["developer"]}:
        raise RuntimeError("Unexpected application or developer privileges")
    owners = db.execute(text("""
        SELECT schemaname, tablename, tableowner FROM pg_tables
        WHERE schemaname <> 'information_schema' AND left(schemaname, 3) <> 'pg_'
    """)).all()
    names = {"roles", "users", "teams", "team_memberships", "alembic_version"}
    if set(owners) != {("portal", name, LOGINS["migrator"]) for name in names}:
        raise RuntimeError("Unexpected tables, schema or ownership")
    seeds = db.execute(text("SELECT code FROM portal.roles")).scalars().all()
    if sorted(seeds) != ["administrator", "resident", "staff"]:
        raise RuntimeError("Unexpected role seeds")
    if db.scalar(text("""
        SELECT EXISTS (SELECT FROM portal.users) OR EXISTS (SELECT FROM portal.teams)
            OR EXISTS (SELECT FROM portal.team_memberships)
    """)):
        raise RuntimeError("Expected no account or team data immediately after upgrade")
    grants = db.execute(text("""
        SELECT grantee, table_name, column_name, privilege_type, is_grantable
        FROM information_schema.column_privileges
        WHERE table_schema = 'portal' AND grantee <> current_user
    """)).all()
    allowed = {("roles", "code"), ("teams", "id"), ("teams", "name"), ("teams", "active")}
    if set(grants) != {(LOGINS["app"], t, c, "SELECT", "NO") for t, c in allowed}:
        raise RuntimeError("Unexpected column permissions")
    if db.scalar(text("""
        SELECT EXISTS (
            SELECT FROM pg_class c, LATERAL aclexplode(c.relacl) a
            WHERE c.relnamespace = 'portal'::regnamespace AND a.grantee <> c.relowner
        )
    """)):
        raise RuntimeError("Unexpected relation-wide privileges")
    if not db.scalar(text("""
        SELECT EXISTS (
            SELECT FROM pg_index i JOIN pg_class idx ON idx.oid = i.indexrelid
            WHERE i.indrelid = 'portal.team_memberships'::regclass
              AND idx.relname = 'one_current_team_per_user'
              AND i.indisvalid AND i.indisunique AND i.indnkeyatts = 1
              AND pg_get_indexdef(i.indexrelid, 1, true) = 'user_id'
              AND pg_get_expr(i.indpred, i.indrelid) = '(ended_at IS NULL)'
        )
    """)):
        raise RuntimeError("Expected the unique open-membership index")
    print("First revision verified. Four application tables, three roles and reference reads only.")


def check(account, after_first=False):
    if after_first and account != "migrator":
        raise RuntimeError("Use the migrator login to inspect the first revision")
    if Path("/admin/password").exists():
        raise RuntimeError("Administrator credentials must not be mounted in tools")
    scripts = ScriptDirectory.from_config(Config("alembic.ini"))
    if not Path(scripts.dir, "script.py.mako").is_file():
        raise RuntimeError("Missing Alembic revision template")
    mounted = [key for key in LOGINS if Path(f"/{key}/password").is_file()]
    if mounted != [account]:
        raise RuntimeError("Expected only the credential for the requested account")
    with development_engine(account).connect() as db:
        db.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"))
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
        if scripts.get_heads() != ["0002_resident_signup"] or scripts.get_revision("0002_resident_signup").down_revision != REVISION:
            raise RuntimeError("Unexpected local revision head")
        if after_first:
            if applied != (REVISION,):
                raise RuntimeError("First revision not applied or unexpected revision")
            check_first_revision(db)
            return
        tables = db.scalar(text("""
            SELECT count(*) FROM pg_tables
            WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
              AND left(schemaname, 3) <> 'pg_'
        """))
        if applied or tables:
            raise RuntimeError("Expected an empty database with the first revision pending")
        print("Permission checks passed. First revision pending. User tables: 0.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("account", choices=LOGINS, nargs="?", default="developer")
    parser.add_argument("--after-first", action="store_true")
    args = parser.parse_args()
    check(args.account, args.after_first)
