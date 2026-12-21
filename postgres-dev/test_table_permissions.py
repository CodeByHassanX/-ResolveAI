"""DB-01 through DB-05. Run on the host with Python and Docker, never against Compose."""
import subprocess
import time
import unittest
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
TABLES = ("roles", "users", "teams", "team_memberships")
MIGRATOR = "resolveai_migrator"
APP = "resolveai_app"
DEVELOPER = "developer"
LOGINS = {MIGRATOR: "migrator", APP: "app", DEVELOPER: "developer"}

# Share only the throwaway migrator credential with the isolated Alembic client.
START = """
umask 077
for dir in /admin /developer /migrator /app; do
    head -c 48 /dev/urandom | base64 > "$dir/password"
    chown postgres:postgres "$dir/password"
done
chown postgres:10001 /migrator/password /app/password
chmod 0440 /migrator/password /app/password
exec docker-entrypoint.sh postgres -c resolveai.disposable=on
"""
PSQL = """
export PGPASSWORD="$(cat /$1/password)"
exec psql -X -qAt -v ON_ERROR_STOP=1 -v VERBOSITY=verbose -h 127.0.0.1 -U "$2" -d resolveai_dev
"""
REVISION = "0001_accounts_and_teams"


def docker(*args, sql=None, check=True):
    return subprocess.run(["docker", *args], input=sql, capture_output=True,
                          text=True, check=check, timeout=60)


class DisposablePostgres(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if docker("version", "--format", "{{.Server.Version}}", check=False).returncode:
            raise RuntimeError("Docker engine unavailable. Start Docker Desktop and retry.")
        if docker("image", "inspect", "resolveai-pgdev-tools", "--format", "{{.Id}}",
                  check=False).returncode:
            raise RuntimeError("Build the tools image with docker compose -f postgres-dev/compose.yaml build tools")
        cls.network = "resolveai-test-" + uuid4().hex
        docker("network", "create", "--internal", cls.network)
        cls.addClassCleanup(docker, "network", "rm", cls.network)
        cls.secret = docker("volume", "create", "--driver", "local", "--opt", "type=tmpfs",
                            "--opt", "device=tmpfs", "--opt", "o=size=1m").stdout.strip()
        cls.addClassCleanup(docker, "volume", "rm", cls.secret)
        cls.app_secret = docker("volume", "create", "--driver", "local", "--opt", "type=tmpfs",
                                "--opt", "device=tmpfs", "--opt", "o=size=1m").stdout.strip()
        cls.addClassCleanup(docker, "volume", "rm", cls.app_secret)
        server = docker(
            "run", "--rm", "-d", "--network", cls.network, "--network-alias", "db",
            "--label", "resolveai.permission-test=true",
            "--tmpfs", "/var/lib/postgresql/data", "--tmpfs", "/admin",
            "--tmpfs", "/developer", "-v", f"{cls.secret}:/migrator", "-v", f"{cls.app_secret}:/app",
            "-v", f"{ROOT / 'init-role.sql'}:/docker-entrypoint-initdb.d/10-role.sql:ro",
            "-v", f"{ROOT / 'permissions.sql'}:/docker-entrypoint-initdb.d/20-permissions.sql:ro",
            "-e", "POSTGRES_DB=resolveai_dev", "-e", "POSTGRES_PASSWORD_FILE=/admin/password",
            "postgres:17-alpine", "sh", "-ec", START,
        )
        cls.server = server.stdout.strip()
        cls.addClassCleanup(cls.stop_server)
        for _ in range(60):
            if docker("exec", cls.server, "pg_isready", "-h", "127.0.0.1",
                      "-U", "postgres", "-d", "resolveai_dev", check=False).returncode == 0:
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("Disposable PostgreSQL did not start")
        cls.client("python", "check.py", "migrator")
        print("Disposable PostgreSQL", cls.query(MIGRATOR, "SHOW server_version"), flush=True)

    @classmethod
    def client(cls, *command, mounts=()):
        if cls.query(MIGRATOR, "SHOW resolveai.disposable") != "on":
            raise RuntimeError("Expected disposable server")
        # Test the checked-out revision and models even if an older image is cached.
        result = docker("run", "--rm", "--read-only", "--network", cls.network,
                        "-v", f"{ROOT / 'check.py'}:/work/check.py:ro",
                        "-v", f"{ROOT / 'models.py'}:/work/models.py:ro",
                        "-v", f"{ROOT / 'alembic' / 'versions'}:/work/alembic/versions:ro",
                        "-v", f"{cls.secret}:/migrator:ro", *mounts, "resolveai-pgdev-tools",
                        *command, check=False)
        if result.returncode:
            raise AssertionError(result.stdout + result.stderr)
        return result.stdout + result.stderr

    @classmethod
    def prepare_tables(cls):
        cls.client("alembic", "upgrade", REVISION)
        cls.client("python", "check.py", "migrator", "--after-first")
        state = cls.query(MIGRATOR, """
            SELECT version_num FROM portal.alembic_version;
            SELECT string_agg(code, ',' ORDER BY code) FROM portal.roles;
            SELECT (SELECT count(*) FROM portal.users) + (SELECT count(*) FROM portal.teams)
                   + (SELECT count(*) FROM portal.team_memberships);
        """)
        if state.splitlines() != [REVISION, "administrator,resident,staff", "0"]:
            raise AssertionError("Unexpected revision or seed data")
        fixture = (ROOT / "table_permissions_fixture.sql").read_text(encoding="utf-8")
        cls.query(MIGRATOR, "BEGIN;\n" + fixture + "\nCOMMIT;")

    @classmethod
    def stop_server(cls):
        docker("stop", cls.server)
        # Docker can return from stop just before --rm finishes.
        for _ in range(20):
            if not docker("ps", "-aq", "--filter", f"id={cls.server}").stdout.strip():
                break
            time.sleep(0.25)
        else:
            raise RuntimeError("Disposable PostgreSQL container was not removed")
        print("Disposable server removed", flush=True)

    @classmethod
    def query(cls, login, sql, *, denied=False):
        if denied:
            # Even unexpected successes must not alter the next scenario's data.
            sql = f"BEGIN;\n{sql};\nROLLBACK;"
        result = docker("exec", "-i", cls.server, "sh", "-ec", PSQL, "client",
                        LOGINS[login], login, sql=sql, check=False)
        if denied:
            if result.returncode != 3 or "ERROR:  42501:" not in result.stderr:
                raise AssertionError(f"Expected insufficient privilege for {login}: {sql}\n{result.stderr}")
        elif result.returncode:
            raise AssertionError(f"Query failed for {login}: {result.stderr}")
        return result.stdout.strip()


class ReadinessRehearsal(DisposablePostgres):
    """Exercise failure paths without mutating either permission-test fixture."""

    def test_checker_rejects_incorrect_states(self):
        def verify():
            self.client("python", "check.py", "migrator", "--after-first")

        with self.assertRaisesRegex(AssertionError, "First revision not applied"):
            verify()
        self.client("alembic", "upgrade", REVISION)
        verify()
        cases = (
            ("GRANT CREATE ON SCHEMA portal TO resolveai_app",
             "REVOKE CREATE ON SCHEMA portal FROM resolveai_app", "Unexpected portal schema permissions"),
            ("GRANT SELECT (email) ON portal.users TO resolveai_app",
             "REVOKE SELECT (email) ON portal.users FROM resolveai_app", "Unexpected column permissions"),
            ("DELETE FROM portal.roles WHERE code='staff'",
             "INSERT INTO portal.roles VALUES ('staff')", "Unexpected role seeds"),
            ("INSERT INTO portal.teams (name) VALUES ('Fixture')",
             "DELETE FROM portal.teams WHERE name='Fixture'", "Expected no account or team data"),
        )
        for change, restore, error in cases:
            with self.subTest(change=change):
                self.query(MIGRATOR, change)
                try:
                    with self.assertRaisesRegex(AssertionError, error):
                        verify()
                finally:
                    self.query(MIGRATOR, restore)
        verify()
        self.query(MIGRATOR, "DROP INDEX portal.one_current_team_per_user")
        with self.assertRaisesRegex(AssertionError, "Expected the unique open-membership index"):
            verify()


class TablePermissions(DisposablePostgres):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.prepare_tables()

    def test_db_01_ownership_and_access(self):
        # A table denial can mask excess schema access. Check each real session.
        for login, expected in ((MIGRATOR, "t|t"), (APP, "t|f"), (DEVELOPER, "f|f")):
            with self.subTest(login=login):
                self.assertEqual(self.query(login, """
                    SELECT current_user, has_schema_privilege('portal','USAGE'),
                           has_schema_privilege('portal','CREATE')
                """), f"{login}|{expected}")
        self.assertEqual(self.query(MIGRATOR, """
            SELECT pg_get_userbyid(nspowner) FROM pg_namespace WHERE nspname='portal'
        """), MIGRATOR)
        self.assertEqual(self.query(MIGRATOR, """
            SELECT tablename FROM pg_tables WHERE schemaname='portal'
            AND tableowner=current_user ORDER BY tablename
        """).splitlines(), sorted((*TABLES, "alembic_version")))
        self.assertEqual(self.query(MIGRATOR, """
            SELECT count(*) FROM pg_auth_members
            WHERE member IN ('resolveai_app'::regrole, 'developer'::regrole, current_user::regrole)
        """), "0")
        self.assertEqual(self.query(MIGRATOR, """
            SELECT grantee,table_name,column_name,privilege_type,is_grantable
            FROM information_schema.column_privileges
            WHERE table_schema='portal' AND grantee<>current_user ORDER BY 1,2,3,4
        """).splitlines(), [
            "resolveai_app|roles|code|SELECT|NO",
            "resolveai_app|teams|active|SELECT|NO",
            "resolveai_app|teams|id|SELECT|NO",
            "resolveai_app|teams|name|SELECT|NO",
        ])
        self.assertEqual(self.query(MIGRATOR, """
            SELECT count(*) FROM pg_class c, LATERAL aclexplode(c.relacl) a
            WHERE c.relnamespace='portal'::regnamespace AND a.grantee<>c.relowner
        """), "0")
        self.assertEqual(self.query(MIGRATOR, """
            SELECT a.grantee::regrole, a.privilege_type, a.is_grantable
            FROM pg_namespace n, LATERAL aclexplode(n.nspacl) a
            WHERE n.nspname='portal' AND a.grantee<>n.nspowner
        """), "resolveai_app|USAGE|f")
        for table in (*TABLES, "alembic_version"):
            self.query(DEVELOPER, f"SELECT * FROM portal.{table}", denied=True)

    def test_db_02_restricted_reads(self):
        self.assertEqual(self.query(APP, "SELECT code FROM portal.roles ORDER BY code").splitlines(),
                         ["administrator", "resident", "staff"])
        self.assertEqual(self.query(APP, "SELECT id IS NOT NULL,name,active FROM portal.teams"),
                         "t|Demo|t")
        for target in ("created_at FROM portal.teams", "* FROM portal.teams", "id FROM portal.users",
                       "password_hash FROM portal.users", "* FROM portal.team_memberships",
                       "* FROM portal.alembic_version"):
            self.query(APP, "SELECT " + target, denied=True)

    def test_db_03_writes_and_delegation(self):
        for table in TABLES:
            column = "code" if table == "roles" else "id"
            for statement in (
                f"INSERT INTO portal.{table} DEFAULT VALUES",
                f"UPDATE portal.{table} SET {column}={column}",
                f"DELETE FROM portal.{table}", f"TRUNCATE portal.{table} CASCADE",
                f"ALTER TABLE portal.{table} ADD COLUMN forbidden int",
                f"DROP TABLE portal.{table} CASCADE",
            ):
                self.query(APP, statement, denied=True)
        # PostgreSQL can issue a warning and grant nothing. Verify the actual result.
        self.query(APP, "GRANT SELECT(code) ON portal.roles TO developer")
        self.assertEqual(self.query(MIGRATOR, """
            SELECT has_column_privilege('developer','portal.roles','code','SELECT')
        """), "f")

    def test_db_04_future_objects(self):
        self.addCleanup(self.query, MIGRATOR, """
            DROP FUNCTION IF EXISTS portal.private_probe();
            ALTER TABLE portal.teams DROP COLUMN IF EXISTS private_note;
        """)
        self.assertEqual(self.query(MIGRATOR, """
            ALTER TABLE portal.teams ADD COLUMN private_note text;
            CREATE FUNCTION portal.private_probe() RETURNS int LANGUAGE sql AS 'SELECT 1';
            SELECT private_note IS NULL,portal.private_probe() FROM portal.teams;
        """), "t|1")
        self.query(APP, "SELECT private_note FROM portal.teams", denied=True)
        self.query(APP, "SELECT portal.private_probe()", denied=True)

    def test_db_05_direct_writes(self):
        snapshot = """
            SELECT u.role_code,m.granted_by,m.ended_at FROM portal.team_memberships m
            JOIN portal.users u ON u.id=m.user_id
        """
        original = self.query(MIGRATOR, snapshot)
        self.assertTrue(original.startswith("staff|") and not original.endswith("|"))
        for statement in (
            "UPDATE portal.users SET role_code='administrator'",
            "UPDATE portal.team_memberships SET granted_by=gen_random_uuid()",
            "DELETE FROM portal.team_memberships",
            "UPDATE portal.team_memberships SET ended_at=NULL",
        ):
            self.query(APP, statement, denied=True)
        self.assertEqual(self.query(MIGRATOR, snapshot), original)

    def test_account_and_team_constraints(self):
        # Check each named constraint rather than accepting any failed statement.
        cases = (
            ("valid_role_code", "INSERT INTO portal.roles (code) VALUES ('unknown')"),
            ("normalized_email", "UPDATE portal.users SET email=upper(email)"),
            ("nonempty_hash", "UPDATE portal.users SET password_hash='  '"),
            ("valid_team_name", "UPDATE portal.teams SET name=' Demo '"),
        )
        for constraint, statement in cases:
            with self.subTest(constraint=constraint):
                self.query(MIGRATOR, f"""
                    BEGIN;
                    DO $test$
                    DECLARE failed_constraint text;
                    BEGIN
                        {statement};
                        RAISE EXCEPTION 'Invalid input accepted';
                    EXCEPTION WHEN check_violation THEN
                        GET STACKED DIAGNOSTICS failed_constraint = CONSTRAINT_NAME;
                        IF failed_constraint IS DISTINCT FROM '{constraint}' THEN RAISE; END IF;
                    END
                    $test$;
                    ROLLBACK;
                """)

    def test_membership_constraints(self):
        self.query(MIGRATOR, """
            BEGIN;
            DO $check$
            DECLARE
                m portal.team_memberships%ROWTYPE;
                failed_constraint text;
            BEGIN
                SELECT * INTO STRICT m FROM portal.team_memberships;
                BEGIN
                    UPDATE portal.team_memberships SET granted_by = user_id;
                    RAISE EXCEPTION 'Self-grant accepted';
                EXCEPTION WHEN check_violation THEN
                    GET STACKED DIAGNOSTICS failed_constraint = CONSTRAINT_NAME;
                    IF failed_constraint <> 'no_self_grant' THEN RAISE; END IF;
                END;
                BEGIN
                    UPDATE portal.team_memberships SET ended_at = started_at - interval '1 second';
                    RAISE EXCEPTION 'Invalid time accepted';
                EXCEPTION WHEN check_violation THEN
                    GET STACKED DIAGNOSTICS failed_constraint = CONSTRAINT_NAME;
                    IF failed_constraint <> 'valid_membership_dates' THEN RAISE; END IF;
                END;
                INSERT INTO portal.team_memberships (user_id,team_id,granted_by)
                VALUES (m.user_id,m.team_id,m.granted_by);
                BEGIN
                    INSERT INTO portal.team_memberships (user_id,team_id,granted_by)
                    VALUES (m.user_id,m.team_id,m.granted_by);
                    RAISE EXCEPTION 'Second open membership accepted';
                EXCEPTION WHEN unique_violation THEN
                    GET STACKED DIAGNOSTICS failed_constraint = CONSTRAINT_NAME;
                    IF failed_constraint <> 'one_current_team_per_user' THEN RAISE; END IF;
                END;
            END
            $check$;
            ROLLBACK;
        """)

    def test_model_alignment(self):
        # Alembic's CLI check requires head. This suite deliberately targets revision one.
        self.client("python", "-c", """
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from connection import development_engine
from models import Base
with development_engine('migrator', for_alembic=True).connect() as db:
    ctx = MigrationContext.configure(db, opts=dict(include_schemas=True, version_table_schema='portal',
        include_name=lambda name, kind, parents: kind != 'schema' or name == 'portal'))
    changes = compare_metadata(ctx, Base.metadata)
    if changes:
        raise RuntimeError(str(changes))
""")

    def test_repeat_upgrade(self):
        snapshot = """
            SELECT version_num FROM portal.alembic_version;
            SELECT code FROM portal.roles ORDER BY code;
            SELECT id, role_code, verified_at, disabled_at, created_at FROM portal.users ORDER BY id;
            SELECT id, name, active, created_at FROM portal.teams ORDER BY id;
            SELECT id, user_id, team_id, granted_by, started_at, ended_at
            FROM portal.team_memberships ORDER BY id;
        """
        before = self.query(MIGRATOR, snapshot)
        self.client("alembic", "upgrade", REVISION)
        self.assertEqual(self.query(MIGRATOR, snapshot), before)


class RollbackRehearsal(TablePermissions):
    """Run the same assertions again after a full downgrade and re-upgrade."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.client("alembic", "downgrade", "base")
        remaining = cls.query(MIGRATOR, """
            SELECT count(*) FROM portal.alembic_version;
            SELECT tablename FROM pg_tables WHERE schemaname='portal';
        """)
        if remaining.splitlines() != ["0", "alembic_version"]:
            raise AssertionError("Downgrade left unexpected tables or revisions")
        print("Rollback verified. Reapplying revision.", flush=True)
        cls.prepare_tables()


if __name__ == "__main__":
    unittest.main(verbosity=2)
