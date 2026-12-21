"""Fictional sessions and complaint projections, only on the disposable server."""

import time
import unittest
from concurrent.futures import ThreadPoolExecutor

from connection import development_engine
from models import Base
from sqlalchemy import text

from . import workflow as w
from .workflow import query

SCHEMA = """
ALTER TABLE teams ADD COLUMN lab_version int NOT NULL DEFAULT 1;
CREATE TABLE lab_sessions(id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid REFERENCES users, fresh bool DEFAULT true, revoked bool DEFAULT false);
CREATE TABLE lab_invites(id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    invited_by uuid REFERENCES users, expires_at timestamptz DEFAULT now()+interval '1 day',
    team_id uuid REFERENCES teams, user_id uuid REFERENCES users, revoked bool DEFAULT false);
CREATE TABLE lab_cases(id int PRIMARY KEY, owner_id uuid REFERENCES users,
    team_id uuid REFERENCES teams, version int DEFAULT 1, tracking text DEFAULT 'fictional',
    status text DEFAULT 'Submitted', pending bool DEFAULT false, timeline text DEFAULT 'Reported');
CREATE TABLE lab_history(case_id int REFERENCES lab_cases, previous_team uuid REFERENCES teams,
    next_team uuid REFERENCES teams, reason text);
CREATE TABLE lab_audit(id int GENERATED ALWAYS AS IDENTITY, actor_id uuid, team_id uuid,
    action text, result text, reason text, recorded_at timestamptz DEFAULT clock_timestamp());
CREATE VIEW lab_coverage AS SELECT m.team_id FROM team_memberships m
    JOIN users u ON u.id=m.user_id WHERE m.ended_at IS NULL AND u.role_code='staff'
    AND u.disabled_at IS NULL AND u.verified_at IS NOT NULL;
"""


class Availability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = development_engine("migrator")
        with w.transaction(cls.engine) as db:
            Base.metadata.create_all(db)
            db.exec_driver_sql(SCHEMA)

    def setUp(self):
        with w.transaction(self.engine) as db:
            db.execute(text("TRUNCATE teams,users,roles,lab_audit CASCADE"))
            db.execute(text("INSERT INTO roles VALUES ('administrator'),('resident'),('staff')"))
            self.users = {}
            for name in ("administrator", "resident", "alice", "bob", "new"):
                role = name if name in ("administrator", "resident") else "staff"
                self.users[name] = query(
                    db,
                    """
                    INSERT INTO users(role_code,email,password_hash,verified_at)
                    VALUES (:role,:email,'fixture',now()) RETURNING id
                """,
                    role=role,
                    email=name + "@example.invalid",
                ).scalar_one()
            self.a, self.b = [
                query(
                    db, "INSERT INTO teams(name) VALUES (:name) RETURNING id", name=name
                ).scalar_one()
                for name in ("A", "B")
            ]
            self.admin = self.login(db, "administrator")
            for team, name in ((self.a, "alice"), (self.b, "bob")):
                w.grant(db, self.admin, team, self.users[name])
            self.alice, self.bob, self.resident, self.new = [
                self.login(db, name) for name in ("alice", "bob", "resident", "new")
            ]

    def login(self, db, name):
        return query(
            db, "INSERT INTO lab_sessions(user_id) VALUES (:id) RETURNING id", id=self.users[name]
        ).scalar_one()

    def report(self, db, team):
        query(
            db,
            "INSERT INTO lab_cases(id,owner_id,team_id) VALUES (1,:owner,:team)",
            owner=self.users["resident"],
            team=team,
        )

    def close(self, db, expected="changed"):
        self.assertEqual(
            w.change_state(db, self.admin, self.a, False, "temporary_closure", 1), expected
        )

    def test_01_visibility(self):
        with w.transaction(self.engine) as db:
            self.close(db)
            self.assertEqual([r["active"] for r in w.directory(db, self.admin)], [False, True])
            self.assertEqual([r["name"] for r in w.directory(db, self.bob)], ["B"])
            for sid in (None, self.resident):
                self.assertRaises(w.Denied, w.directory, db, sid)

    def test_02_authentication_and_reason(self):
        with w.transaction(self.engine) as db:
            expired = self.login(db, "administrator")
            query(db, "UPDATE lab_sessions SET fresh=false WHERE id=:id", id=expired)
            for active, version in [(False, 1), (True, 2)]:
                reason = "reopened" if active else "retired"
                for who, code in [(self.bob, reason), (expired, reason), (self.admin, "")]:
                    self.assertNotEqual(
                        w.change_state(db, who, self.a, active, code, version), "changed"
                    )
                self.assertEqual(w.directory(db, self.admin)[0]["active"], not active)
                if not active:
                    self.close(db)
            self.assertEqual(sum(r["result"] != "changed" for r in w.audit(db, self.admin)), 6)

    def test_03_all_assignments_block(self):
        with w.transaction(self.engine) as db:
            self.report(db, self.a)
            for active, reason, version in [("false", "reopened", 1), (False, "retired", True)]:
                self.assertEqual(
                    w.change_state(db, self.admin, self.a, active, reason, version),
                    "invalid_request",
                )
            for status, pending in [("Submitted", False), ("Resolved", False), ("Resolved", True)]:
                query(db, "UPDATE lab_cases SET status=:s,pending=:p", s=status, p=pending)
                self.close(db, "assigned_reports")
                row = w.directory(db, self.admin)[0]
                self.assertEqual(row["assignments"], 1)
                self.assertNotIn("tracking", row)
                self.assertTrue(row["active"])

    def test_04_pending_handoff(self):
        with w.transaction(self.engine) as db:
            self.report(db, self.a)
            query(
                db,
                "UPDATE lab_cases SET pending=true,status='Resolved',timeline='Reported, resolved'",
            )
            before = w.track(db, self.resident, 1)
            w.transfer(db, self.alice, 1, self.b, 1, "Coverage change")
            self.assertEqual(w.track(db, self.resident, 1), before)
            self.assertRaises(w.Denied, w.staff_action, db, self.alice, "review", 1, 2)
            with self.assertRaisesRegex(w.Denied, "stale"):
                w.staff_action(db, self.bob, "review", 1, 1)
            w.staff_action(db, self.bob, "review", 1, 2)
            self.assertFalse(w.track(db, self.resident, 1).pending)
            self.assertEqual(query(db, "SELECT previous_team FROM lab_history").scalar(), self.a)

    def test_05_past_assignments(self):
        with w.transaction(self.engine) as db:
            self.report(db, self.a)
            w.transfer(db, self.alice, 1, self.b, 1, "Coverage change")
            self.close(db)
            self.assertEqual(query(db, "SELECT previous_team FROM lab_history").scalar(), self.a)
            self.assertTrue(
                query(
                    db, "SELECT ended_at FROM team_memberships WHERE team_id=:a", a=self.a
                ).scalar_one()
            )
            self.assertEqual(len(w.audit(db, self.admin)), 1)

    def test_06_old_session(self):
        with w.transaction(self.engine) as db:
            self.report(db, None)
            self.close(db)
            for action in ("queue", "intake", "count", "chart", "details", "review", "status"):
                with self.assertRaisesRegex(w.Denied, "invalid_session"):
                    w.staff_action(db, self.alice, action, 1)
            self.assertEqual(query(db, "SELECT version FROM lab_cases").scalar_one(), 1)
            self.assertRaises(w.Denied, w.claim, db, self.bob, 1, self.a, 1, "Claim report")
            self.assertRaises(w.Denied, w.claim, db, self.bob, 1, self.b, 1, "")
            self.assertRaises(w.Denied, w.claim, db, self.bob, 1, self.b, 0, "Claim report")
            w.claim(db, self.bob, 1, self.b, 1, "Claim report")
            self.assertEqual(
                query(db, "SELECT previous_team,next_team,reason FROM lab_history").one(),
                (None, self.b, "Claim report"),
            )
            self.assertRaises(w.Denied, w.staff_action, db, self.bob, "status", 1, 1)
            w.staff_action(db, self.bob, "status", 1, 2)

    def test_07_saved_ids(self):
        with w.transaction(self.engine) as db:
            self.report(db, self.b)
            member = self.users["new"]
            invitation = w.invite(db, self.admin, self.a, member)
            self.close(db)
            self.assertRaises(w.Denied, w.transfer, db, self.bob, 1, self.a, 1, "Attempt transfer")
            self.assertRaises(w.Denied, w.claim, db, self.bob, 1, self.a, 1, "Attempt claim")
            self.assertRaises(w.Denied, w.grant, db, self.admin, self.a, member)
            self.assertRaises(w.Denied, w.invite, db, self.admin, self.a, member)
            self.assertRaises(w.Denied, w.accept, db, self.new, invitation)
            self.assertEqual(query(db, "SELECT team_id FROM lab_cases").scalar_one(), self.b)
            self.assertEqual(
                query(db, "SELECT count(*) FROM lab_invites WHERE NOT revoked").scalar(), 0
            )

    def test_08_no_coverage(self):
        with w.transaction(self.engine) as db:
            self.report(db, self.a)
            query(db, "UPDATE users SET disabled_at=now() WHERE id=:id", id=self.users["alice"])
            self.assertRaises(w.Denied, w.staff_action, db, self.alice, "queue")
            row = w.directory(db, self.admin)[0]
            self.assertEqual((row["active"], row["staffed"], row["assignments"]), (True, False, 1))
            self.assertNotIn(self.a, [r["id"] for r in w.directory(db, self.bob)])

    def test_09_unstaffed_destination(self):
        with w.transaction(self.engine) as db:
            self.report(db, self.a)
            query(db, "UPDATE users SET disabled_at=now() WHERE id=:id", id=self.users["bob"])
            self.assertRaises(
                w.Denied, w.transfer, db, self.alice, 1, self.b, 1, "Attempt transfer"
            )
            self.close(db, "assigned_reports")
            w.grant(db, self.admin, self.b, self.users["new"])
            w.transfer(db, self.alice, 1, self.b, 1, "Restored coverage")
            self.close(db)

    def test_10_concurrent_transfer_and_closure(self):
        def move(db, version):
            w.transfer(db, self.bob, 1, self.a, version, "Transfer request")

        def second(closing):
            with w.transaction(self.engine) as db:
                if closing:
                    self.close(db, "assigned_reports")
                else:
                    with self.assertRaisesRegex(w.Denied, "unavailable"):
                        move(db, 3)

        for transfer_first in (True, False):
            with ThreadPoolExecutor(max_workers=1) as pool:
                with w.transaction(self.engine) as db:
                    if transfer_first:
                        self.report(db, self.b)
                        move(db, 1)
                    else:
                        w.transfer(db, self.alice, 1, self.b, 2, "Transfer back")
                        self.close(db)
                    future = pool.submit(second, transfer_first)
                    # Require the second connection to reach the lock before commit.
                    deadline = time.monotonic() + 5
                    while not query(
                        db,
                        """SELECT EXISTS(SELECT FROM pg_locks
                            WHERE locktype='advisory' AND objid=311001 AND NOT granted)""",
                    ).scalar():
                        self.assertLess(time.monotonic(), deadline)
                        time.sleep(0.02)
                future.result(timeout=10)
            with w.transaction(self.engine) as db:
                self.assertEqual(
                    query(db, "SELECT team_id FROM lab_cases").scalar_one(),
                    self.a if transfer_first else self.b,
                )

    def test_11_reactivation(self):
        with w.transaction(self.engine) as db:
            old = w.invite(db, self.admin, self.a, self.users["new"])
            self.close(db)
            self.assertEqual(w.change_state(db, self.admin, self.a, True, "reopened", 2), "changed")
            self.assertRaises(w.Denied, w.accept, db, self.new, old)
            self.assertFalse(w.directory(db, self.admin)[0]["staffed"])
            w.grant(db, self.admin, self.a, self.users["alice"])
            self.assertRaises(w.Denied, w.staff_team, db, self.alice)
            self.assertEqual(w.staff_team(db, self.login(db, "alice")), self.a)
            invitation = w.invite(db, self.admin, self.a, self.users["new"])
            w.accept(db, self.new, invitation)
            self.assertEqual(w.staff_team(db, self.login(db, "new")), self.a)
            self.assertEqual(
                query(
                    db,
                    "SELECT count(*),count(ended_at) FROM team_memberships WHERE team_id=:a",
                    a=self.a,
                ).one(),
                (3, 1),
            )

    def test_12_audit_and_retry(self):
        with w.transaction(self.engine) as db:
            self.close(db)
            self.close(db, "stale")
            self.assertRaises(w.Denied, w.audit, db, self.bob)
            events = w.audit(db, self.admin)
            self.assertEqual([e["result"] for e in events], ["changed", "stale"])
            self.assertEqual(events[0]["actor_id"], self.users["administrator"])
            self.assertEqual(events[0]["reason"], "temporary_closure")
            self.assertEqual(
                set(events[0]),
                {"id", "actor_id", "team_id", "action", "reason", "result", "recorded_at"},
            )
