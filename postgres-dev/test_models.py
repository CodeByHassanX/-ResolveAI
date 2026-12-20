"""Integration checks against temporary PostgreSQL tables, using only fictional users."""
import unittest
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import func, select, text, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from connection import development_engine
from models import Base, Role, Team, TeamMembership, User


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = development_engine().connect().execution_options(
            schema_translate_map={"portal": "pg_temp"}
        )
        cls.addClassCleanup(cls.db.close)
        cls.addClassCleanup(cls.db.rollback)
        if cls.db.execute(text("SELECT current_database(), current_user")).one() != (
            "resolveai_dev", "developer"
        ):
            raise RuntimeError("Wrong test database")
        if {t.schema for t in Base.metadata.tables.values()} != {"portal"}:
            raise RuntimeError("Unexpected model schema")
        # pg_temp is private to this connection. Never create the portal schema.
        Base.metadata.create_all(cls.db, checkfirst=False)
        temporary = cls.db.scalars(text("""
            SELECT relname FROM pg_class
            WHERE relnamespace = pg_my_temp_schema()
              AND relpersistence = 't' AND relkind = 'r'
        """)).all()
        if set(temporary) != {"roles", "users", "teams", "team_memberships"}:
            raise RuntimeError("Expected four temporary tables")

    def setUp(self):
        self.session = Session(self.db, join_transaction_mode="create_savepoint")
        self.addCleanup(self.session.close)
        self.session.add_all(Role(code=code) for code in ("resident", "staff", "administrator"))
        self.session.flush()
        self.admin = self.account("administrator")
        self.staff = self.account("staff")
        self.resident = self.account("resident")
        self.team = Team(name=" Waste Collection Demo Team ")
        self.other = Team(name="سڑکوں کی مرمت")
        self.session.add_all([self.team, self.other])
        self.session.flush()

    def account(self, role):
        user = User(email=f"{role}@example.invalid", role_code=role,
                    password_hash="synthetic-test-only", verified_at=datetime.now(timezone.utc))
        self.session.add(user)
        return user

    def grant(self, **fields):
        values = dict(user_id=self.staff.id, granted_by=self.admin.id, team_id=self.team.id)
        membership = TeamMembership(**(values | fields))
        self.session.add(membership)
        self.session.flush()
        return membership

    def test_default_resident_and_email(self):
        user = User(email="  Sample@Example.Invalid ", password_hash="test-only")
        self.session.add(user)
        self.session.flush()
        self.assertEqual(user.email, "sample@example.invalid")
        self.assertEqual(user.role.code, "resident")
        self.assertIsInstance(user.id, UUID)
        self.assertIsNotNone(user.created_at.utcoffset())
        self.assertIsNone(user.verified_at)
        self.assertNotIn("test-only", repr(user))

    def test_account_constraints(self):
        for email, role, password in [
            (" STAFF@example.invalid ", "resident", "fixture"),
            ("  ", "resident", "fixture"),
            ("user@example.invalid", "guest", "fixture"),
            ("user@example.invalid", "staff", " "),
        ]:
            with self.subTest(email=email, role=role), self.assertRaises(IntegrityError):
                with self.session.begin_nested():
                    self.session.add(User(email=email, role_code=role, password_hash=password))
        with self.assertRaises(IntegrityError):
            with self.session.begin_nested():
                self.session.add(Role(code="guest"))

    def test_teams(self):
        self.assertTrue(self.team.active)
        self.assertEqual(self.team.name, "Waste Collection Demo Team")
        self.session.refresh(self.other)
        self.assertEqual(self.other.name, "سڑکوں کی مرمت")
        for name in [" \t", "Waste Collection Demo Team"]:
            with self.assertRaises(IntegrityError), self.session.begin_nested():
                self.session.add(Team(name=name))

    def test_relationships(self):
        membership = TeamMembership(member=self.staff, grantor=self.admin, team=self.team)
        self.session.add(membership)
        self.session.flush()
        self.session.expire_all()
        self.assertEqual(self.team.memberships, [membership])
        self.assertEqual(self.staff.memberships, [membership])
        self.assertEqual(self.admin.grants, [membership])
        self.assertEqual(membership.grantor.role.code, "administrator")
        self.assertEqual(membership.member.role.users, [self.staff])

    def test_invalid_grants(self):
        for fields in [{"user_id": self.resident.id}, {"granted_by": self.staff.id},
                       {"granted_by": self.resident.id}]:
            with self.assertRaises(ValueError), self.session.begin_nested():
                self.grant(**fields)
        for row, field, value in [
            (self.team, "active", False), (self.admin, "verified_at", None),
            (self.staff, "verified_at", None),
            (self.staff, "disabled_at", datetime.now(timezone.utc)),
            (self.admin, "disabled_at", datetime.now(timezone.utc)),
        ]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                with self.session.begin_nested():
                    setattr(row, field, value)
                    self.session.flush()
                    self.grant()

    def test_one_current_team_and_transfer(self):
        first = self.grant()
        with self.assertRaises(IntegrityError), self.session.begin_nested():
            self.grant(team_id=self.other.id)
        first.ended_at = first.started_at + timedelta(seconds=1)
        self.session.flush()
        second = self.grant(team_id=self.other.id, started_at=first.ended_at)
        self.session.expire_all()
        self.assertEqual(self.staff.memberships, [first, second])
        self.assertIsNone(second.ended_at)
        self.assertEqual(first.team, self.team)
        self.assertEqual(second.team, self.other)

    def test_invalid_dates_and_history_changes(self):
        row = self.grant()
        with self.assertRaises(IntegrityError), self.session.begin_nested():
            row.ended_at = row.started_at
        with self.assertRaises(ValueError), self.session.begin_nested():
            row.team = self.other
        row.ended_at = row.started_at + timedelta(seconds=2)
        self.session.flush()
        with self.assertRaises(ValueError), self.session.begin_nested():
            row.ended_at = None
        with self.assertRaises(ValueError), self.session.begin_nested():
            self.session.delete(row)

    def test_foreign_keys_retain_history(self):
        self.grant()
        for parent in [self.staff, self.admin, self.team, self.staff.role]:
            with self.assertRaises(IntegrityError), self.session.begin_nested():
                self.session.delete(parent)
        self.assertEqual(self.session.scalar(select(func.count()).select_from(TeamMembership)), 1)

    def test_stale_end_date_cannot_replace_history(self):
        row = self.grant()
        original_end = row.started_at + timedelta(seconds=1)
        # Simulate another writer ending this row without refreshing the ORM object.
        self.session.connection().execute(
            update(TeamMembership.__table__)
            .where(TeamMembership.id == row.id)
            .values(ended_at=original_end)
        )
        self.assertIsNone(row.ended_at)
        with self.assertRaisesRegex(ValueError, "ended membership"), self.session.begin_nested():
            row.ended_at = original_end + timedelta(seconds=1)
        self.session.refresh(row)
        self.assertEqual(row.ended_at, original_end)

    def test_end_membership_before_changing_staff_role(self):
        membership = self.grant()
        with self.assertRaisesRegex(ValueError, "membership"), self.session.begin_nested():
            self.staff.role = self.admin.role
        with self.assertRaisesRegex(ValueError, "membership"), self.session.begin_nested():
            self.staff.role_code = "resident"
        membership.ended_at = membership.started_at + timedelta(seconds=1)
        self.session.flush()
        self.staff.role_code = "administrator"
        self.session.flush()
        self.session.expire_all()
        self.assertEqual(self.staff.role.code, "administrator")
        self.assertEqual(self.staff.memberships, [membership])

    def test_suspension_preserves_membership_history(self):
        membership = self.grant()
        self.staff.disabled_at = datetime.now(timezone.utc)
        self.session.flush()
        self.session.expire_all()
        self.assertIsNotNone(self.staff.disabled_at)
        self.assertEqual(self.staff.memberships, [membership])


if __name__ == "__main__":
    unittest.main()
