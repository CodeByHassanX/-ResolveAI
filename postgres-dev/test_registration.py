"""Exercise the real FastAPI stack with only a disposable app credential."""

import unittest

from test_table_permissions import (
    APP,
    DEVELOPER,
    MIGRATOR,
    REVISION,
    ROOT,
    DisposablePostgres,
    docker,
)

SIGNUP = "0002_resident_signup"


class Registration(DisposablePostgres):
    def test_signup_and_rollback(self):
        self.client("alembic", "upgrade", SIGNUP)
        self.client("alembic", "check")
        self.query(APP, "SELECT password_hash FROM portal.users", denied=True)
        self.query(APP, "INSERT INTO portal.users DEFAULT VALUES", denied=True)
        self.query(
            APP, "UPDATE portal.users SET role_code='administrator'", denied=True
        )
        self.query(
            DEVELOPER,
            "SELECT portal.register_resident('a@example.org','bad')",
            denied=True,
        )
        backend = ROOT.parent / "backend"
        result = docker(
            "run",
            "--rm",
            "--read-only",
            "--tmpfs",
            "/tmp",
            "--network",
            self.network,
            "-v",
            f"{self.app_secret}:/run/resolveai-app:ro",
            "-v",
            f"{backend / 'resolveai'}:/app/backend/resolveai:ro",
            "-i",
            "resolveai-registration-tests",
            "python",
            "-",
            check=False,
            sql="""
import secrets, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
from resolveai.app import create_app
from resolveai.registration import save_resident
import psycopg

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    with TestClient(create_app(root/'empty', root/'reviews.sqlite3', staff_key=secrets.token_urlsafe())) as client:
        headers = {'X-Review-Token':client.get('/api/session').json()['review_token']}
        password = secrets.token_urlsafe(24)
        def signup(address):
            r = client.post('/api/auth/register',headers=headers,json={'email':address,'password':password})
            assert r.status_code == 202, r.status_code
            assert r.json() == {'status':'accepted'}
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(signup,[' Trial@Example.org ', 'trial@example.org']))
        signup('second@example.org')
        try:
            save_resident('bad@example.org', 'not-a-hash')
        except psycopg.errors.InvalidParameterValue:
            pass
        else:
            raise AssertionError('Invalid hash accepted')
""",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        snapshot = """
            SELECT count(*),count(DISTINCT password_hash),
                   bool_and(role_code='resident' AND verified_at IS NULL AND disabled_at IS NULL
                            AND password_hash LIKE '$argon2id$%'),
                   string_agg(email, ',' ORDER BY email)
            FROM portal.users
        """
        expected = "2|2|t|second@example.org,trial@example.org"
        self.assertEqual(self.query(MIGRATOR, snapshot), expected)
        # The other resident's hash is valid but different. Reusing it would
        # reduce the distinct hash count if signup overwrote the first account.
        self.query(
            MIGRATOR,
            """
            SELECT portal.register_resident('trial@example.org', password_hash)
            FROM portal.users WHERE email = 'second@example.org'
        """,
        )
        self.assertEqual(self.query(MIGRATOR, snapshot), expected)
        self.client("alembic", "downgrade", REVISION)
        self.assertEqual(
            self.query(
                MIGRATOR,
                """
            SELECT to_regprocedure('portal.register_resident(text,text)') IS NULL
        """,
            ),
            "t",
        )
        self.assertEqual(self.query(MIGRATOR, snapshot), expected)


if __name__ == "__main__":
    unittest.main()
