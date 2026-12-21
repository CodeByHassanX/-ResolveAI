"""DB-01 through DB-05. Run on the host with Python and Docker, never against Compose."""
from pathlib import Path
import subprocess
import time
import unittest


ROOT = Path(__file__).resolve().parent
TABLES = ("roles", "users", "teams", "team_memberships")
MIGRATOR = "resolveai_migrator"
APP = "resolveai_app"
DEVELOPER = "developer"
LOGINS = {MIGRATOR: "migrator", APP: "app", DEVELOPER: "developer"}

# Credentials never leave the disposable server. The container has no external
# network, published ports, existing data volumes or configurable database URL.
START = """
umask 077
for dir in /admin /developer /migrator /app; do
    head -c 48 /dev/urandom | base64 > "$dir/password"
    chown postgres:postgres "$dir/password"
done
exec docker-entrypoint.sh postgres -c resolveai.disposable=on
"""
PSQL = """
export PGPASSWORD="$(cat /$1/password)"
exec psql -X -qAt -v ON_ERROR_STOP=1 -v VERBOSITY=verbose -h 127.0.0.1 -U "$2" -d resolveai_dev
"""
DDL = """
from sqlalchemy.dialects.postgresql import dialect
from sqlalchemy.schema import CreateIndex, CreateTable
from models import Base

for table in Base.metadata.sorted_tables:
    for statement in [CreateTable(table), *(CreateIndex(i) for i in table.indexes)]:
        print(str(statement.compile(dialect=dialect())).strip() + ";")
"""


def docker(*args, sql=None, check=True):
    return subprocess.run(["docker", *args], input=sql, capture_output=True,
                          text=True, check=check, timeout=60)


class TablePermissions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if docker("version", "--format", "{{.Server.Version}}", check=False).returncode:
            raise RuntimeError("Docker engine unavailable. Start Docker Desktop and retry.")
        if docker("image", "inspect", "resolveai-pgdev-tools", "--format", "{{.Id}}",
                  check=False).returncode:
            raise RuntimeError("Build the tools image with docker compose -f postgres-dev/compose.yaml build tools")
        ddl = docker("run", "--rm", "-i", "--network", "none",
                     "-v", f"{ROOT / 'models.py'}:/work/models.py:ro",
                     "resolveai-pgdev-tools", "python", "-", sql=DDL).stdout
        server = docker(
            "run", "--rm", "-d", "--network", "none", "--label", "resolveai.permission-test=true",
            "--tmpfs", "/var/lib/postgresql/data", "--tmpfs", "/admin",
            "--tmpfs", "/developer", "--tmpfs", "/migrator", "--tmpfs", "/app",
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
        fixture = (ROOT / "table_permissions_fixture.sql").read_text(encoding="utf-8")
        cls.query(MIGRATOR, "BEGIN;\n" + ddl + "\n" + fixture + "\nCOMMIT;")
        print("Disposable PostgreSQL", cls.query(MIGRATOR, "SHOW server_version"), flush=True)

    @classmethod
    def stop_server(cls):
        docker("stop", cls.server)
        if docker("ps", "-aq", "--filter", f"id={cls.server}").stdout.strip():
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
