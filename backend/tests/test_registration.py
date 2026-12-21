"""Signup request boundaries. The default suite never connects to PostgreSQL."""

import secrets
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from resolveai.app import create_app
from resolveai.registration import HASHER

URL = "/api/auth/register"


class SignupTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.client = TestClient(
            create_app(
                root / "absent",
                root / "reviews.sqlite3",
                staff_key=secrets.token_urlsafe(),
            )
        )
        self.addCleanup(self.client.close)
        self.headers = {
            "X-Review-Token": self.client.get("/api/session").json()["review_token"]
        }
        self.data = {
            "email": "  Test@Example.org ",
            "password": secrets.token_urlsafe(24),
        }

    @patch("resolveai.registration.save_resident")
    def test_hash_and_normalization(self, save):
        for _ in range(2):
            response = self.client.post(URL, headers=self.headers, json=self.data)
            self.assertEqual(response.status_code, 202)
            self.assertEqual(response.json(), {"status": "accepted"})
            self.assertEqual(response.headers["cache-control"], "no-store")
        first, second = save.call_args_list
        self.assertEqual(first.args[0], "test@example.org")
        self.assertTrue(first.args[1].startswith("$argon2id$"))
        self.assertTrue(HASHER.verify(first.args[1], self.data["password"]))
        self.assertNotEqual(first.args[1], second.args[1])

    @patch("resolveai.registration.save_resident")
    def test_invalid_data_never_echoed(self, save):
        for extra in [
            {"role_code": "administrator"},
            {"verified_at": "today"},
            {"email": "bad"},
            {"password": "short"},
            {"password": " " * 20},
            {"password": "x" * 129},
            {"password": None},
        ]:
            r = self.client.post(URL, headers=self.headers, json={**self.data, **extra})
            self.assertEqual(r.status_code, 422)
            self.assertNotIn(self.data["password"], r.text)
            self.assertNotIn("Example.org", r.text)
        headers = {**self.headers, "Content-Type": "application/json"}
        self.assertEqual(
            self.client.post(URL, headers=headers, content=b"{").status_code, 422
        )
        self.assertEqual(
            self.client.post(URL, headers=headers, content=b"x" * 4097).status_code, 413
        )
        save.assert_not_called()

    @patch("resolveai.registration.save_resident")
    def test_repeated_fields_and_content_type(self, save):
        raw = b'{"email":"a@example.org","email":"b@example.org","password":"a fictional passphrase"}'
        for kind, expected in [("text/plain", 415), ("application/json", 422)]:
            headers = {**self.headers, "Content-Type": kind}
            response = self.client.post(URL, headers=headers, content=raw)
            self.assertEqual(response.status_code, expected)
            self.assertNotIn("passphrase", response.text)
        save.assert_not_called()

    @patch("resolveai.registration.save_resident")
    def test_unicode_password_boundaries(self, save):
        for length in (15, 128):
            password = "🔐" * length
            response = self.client.post(
                URL, headers=self.headers, json={**self.data, "password": password}
            )
            self.assertEqual(response.status_code, 202)
            self.assertTrue(HASHER.verify(save.call_args.args[1], password))

    def test_origin_token_and_throttle(self):
        self.assertEqual(self.client.post(URL, json=self.data).status_code, 403)
        bad = {**self.headers, "Origin": "https://example.invalid"}
        self.assertEqual(
            self.client.post(URL, headers=bad, json=self.data).status_code, 403
        )
        for _ in range(10):
            self.assertEqual(
                self.client.post(URL, headers=self.headers, json={}).status_code, 422
            )
        self.assertEqual(
            self.client.post(URL, headers=self.headers, json=self.data).status_code, 429
        )

    @patch(
        "resolveai.registration.save_resident",
        side_effect=psycopg.OperationalError("private"),
    )
    def test_guest_survives_database_outage(self, _):
        r = self.client.post(URL, headers=self.headers, json=self.data)
        self.assertEqual(r.status_code, 503)
        self.assertNotIn("private", r.text)
        report = self.client.post(
            "/api/demo/complaints",
            headers=self.headers,
            json={
                "title": "Fictional pothole",
                "category": "Pothole",
                "description": "Synthetic guest report for a local test.",
                "location": "Test park",
            },
        )
        self.assertEqual(report.status_code, 201)
        code = report.json()["tracking_number"]
        tracked = self.client.post(
            "/api/demo/track", headers=self.headers, json={"tracking_number": code}
        )
        self.assertEqual(tracked.json()["tracking_number"], code)
