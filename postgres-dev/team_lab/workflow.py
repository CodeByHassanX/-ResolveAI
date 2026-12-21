"""Disposable policy rehearsal. No HTTP routes or connections to the demo app."""

from contextlib import contextmanager

from sqlalchemy import text


class Denied(Exception):
    """A controlled rejection without private record details."""


def query(db, statement, **params):
    return db.execute(text(statement), params)


def guard(db):
    if db.scalar(text("SELECT current_setting('resolveai.disposable', true)")) != "on":
        raise RuntimeError("Requires the disposable test database")


@contextmanager
def transaction(engine):
    with engine.begin() as db:
        guard(db)
        db.execute(text("SET LOCAL lock_timeout='10s'"))
        # Serialize pilot operations across connections, including destination
        # checks. This simple lock is deliberately limited to the test server.
        db.execute(text("SELECT pg_advisory_xact_lock(311001)"))
        yield db


def actor(db, session):
    row = (
        query(
            db,
            """
        SELECT u.id, u.role_code, s.fresh, m.team_id
        FROM lab_sessions s JOIN users u ON s.user_id=u.id
        LEFT JOIN team_memberships m ON m.user_id=u.id AND m.ended_at IS NULL
        WHERE s.id=:session AND NOT s.revoked AND u.disabled_at IS NULL
          AND u.verified_at IS NOT NULL
    """,
            session=session,
        )
        .mappings()
        .one_or_none()
    )
    if not row:
        raise Denied("invalid_session")
    return row


def administrator(user):
    if user["role_code"] != "administrator" or not user["fresh"]:
        raise Denied("fresh_admin_required")


def available(db, team):
    if not query(db, "SELECT active FROM teams WHERE id=:id", id=team).scalar():
        raise Denied("unavailable")


def staff_team(db, session):
    user = actor(db, session)
    if user["role_code"] != "staff" or not user["team_id"]:
        raise Denied("staff_required")
    available(db, user["team_id"])
    return user["team_id"]


def change_state(db, session, team, active, reason, version):
    """Return a rejection code so the surrounding transaction can retain the audit."""
    user = None
    result = "changed"
    try:
        user = actor(db, session)
        administrator(user)
        if type(active) is not bool or type(version) is not int:
            raise Denied("invalid_request")
        reasons = {"reopened"} if active else {"temporary_closure", "retired"}
        if not isinstance(reason, str) or reason not in reasons:
            raise Denied("invalid_reason")
        current = query(
            db, "SELECT active, lab_version FROM teams WHERE id=:id FOR UPDATE", id=team
        ).one_or_none()
        if not current or current.lab_version != version or current.active == active:
            raise Denied("stale")
        if (
            not active
            and query(db, "SELECT count(*) FROM lab_cases WHERE team_id=:id", id=team).scalar()
        ):
            raise Denied("assigned_reports")
    except Denied as error:
        result = str(error)
    else:
        if not active:
            query(
                db,
                """
                WITH ended AS (
                    UPDATE team_memberships SET ended_at=clock_timestamp()
                    WHERE team_id=:id AND ended_at IS NULL RETURNING user_id
                )
                UPDATE lab_sessions SET revoked=true WHERE user_id IN (SELECT user_id FROM ended)
            """,
                id=team,
            )
            query(db, "UPDATE lab_invites SET revoked=true WHERE team_id=:id", id=team)
        query(
            db,
            "UPDATE teams SET active=:active, lab_version=lab_version+1 WHERE id=:id",
            active=active,
            id=team,
        )
    query(
        db,
        """
        INSERT INTO lab_audit(actor_id,team_id,action,result,reason)
        VALUES (:actor,:team,:action,:result,:reason)
    """,
        actor=user["id"] if user else None,
        team=team,
        action=("activate" if active else "deactivate") if type(active) is bool else "invalid",
        result=result,
        reason=reason if result == "changed" else result,
    )
    return result


def directory(db, session):
    user = actor(db, session)
    if user["role_code"] == "administrator":
        return (
            query(
                db,
                """
            SELECT id,name,active,lab_version,
                (SELECT count(*) FROM lab_cases c WHERE c.team_id=t.id) AS assignments,
                EXISTS(SELECT FROM lab_coverage v WHERE v.team_id=t.id) AS staffed
            FROM teams t ORDER BY name
        """,
            )
            .mappings()
            .all()
        )
    staff_team(db, session)
    return (
        query(
            db,
            """
        SELECT id,name FROM teams WHERE active AND id IN (SELECT team_id FROM lab_coverage)
        ORDER BY name
    """,
        )
        .mappings()
        .all()
    )


def _assign(db, case, source, destination, version, reason):
    if not isinstance(reason, str) or not 5 <= len(reason.strip()) <= 500 or destination == source:
        raise Denied("invalid_handoff")
    available(db, destination)
    if not query(db, "SELECT 1 FROM lab_coverage WHERE team_id=:id", id=destination).scalar():
        raise Denied("unstaffed")
    if not query(
        db,
        """
        UPDATE lab_cases SET team_id=:dest, version=version+1
        WHERE id=:case AND team_id IS NOT DISTINCT FROM :source AND version=:version
    """,
        dest=destination,
        case=case,
        source=source,
        version=version,
    ).rowcount:
        raise Denied("stale")
    query(
        db,
        """
        INSERT INTO lab_history(case_id,previous_team,next_team,reason)
        VALUES (:case,:source,:dest,:reason)
    """,
        case=case,
        source=source,
        dest=destination,
        reason=reason.strip(),
    )


def transfer(db, session, case, destination, version, reason):
    _assign(db, case, staff_team(db, session), destination, version, reason)


def claim(db, session, case, destination, version, reason):
    if staff_team(db, session) != destination:
        raise Denied("wrong_team")
    _assign(db, case, None, destination, version, reason)


def staff_action(db, session, action, case=None, version=None):
    team = staff_team(db, session)
    if action == "intake":
        return query(db, "SELECT id FROM lab_cases WHERE team_id IS NULL").scalars().all()
    if action in ("queue", "count", "chart"):
        items = query(db, "SELECT id FROM lab_cases WHERE team_id=:id", id=team).scalars().all()
        return items if action == "queue" else len(items)
    item = query(
        db,
        "SELECT status,pending,version FROM lab_cases WHERE team_id=:id AND id=:case FOR UPDATE",
        id=team,
        case=case,
    ).one_or_none()
    if not item:
        raise Denied("unavailable")
    if action == "details":
        return item
    if item.version != version:
        raise Denied("stale")
    if action == "review" and item.pending:
        query(db, "UPDATE lab_cases SET pending=false, version=version+1 WHERE id=:case", case=case)
    elif action == "status" and not item.pending and item.status == "Submitted":
        query(
            db,
            "UPDATE lab_cases SET status='In review', version=version+1 WHERE id=:case",
            case=case,
        )
    else:
        raise Denied("invalid_action")


def track(db, session, case):
    user = actor(db, session)
    if user["role_code"] != "resident":
        raise Denied("unavailable")
    row = query(
        db,
        """SELECT tracking,status,pending,timeline FROM lab_cases
                        WHERE owner_id=:owner AND id=:case""",
        owner=user["id"],
        case=case,
    ).one_or_none()
    if not row:
        raise Denied("unavailable")
    return row


def grant(db, session, team, member):
    admin = actor(db, session)
    administrator(admin)
    available(db, team)
    if not query(
        db,
        """
        INSERT INTO team_memberships(user_id,team_id,granted_by)
        SELECT id,:team,:admin FROM users WHERE id=:member AND role_code='staff'
          AND verified_at IS NOT NULL AND disabled_at IS NULL
          AND NOT EXISTS (SELECT FROM team_memberships WHERE user_id=:member AND ended_at IS NULL)
    """,
        team=team,
        admin=admin["id"],
        member=member,
    ).rowcount:
        raise Denied("ineligible")
    query(db, "UPDATE lab_sessions SET revoked=true WHERE user_id=:member", member=member)


def invite(db, session, team, member):
    admin = actor(db, session)
    administrator(admin)
    available(db, team)
    return query(
        db,
        """INSERT INTO lab_invites(team_id,user_id,invited_by)
                         VALUES (:team,:member,:admin) RETURNING id""",
        team=team,
        member=member,
        admin=admin["id"],
    ).scalar_one()


def accept(db, session, invitation):
    user = actor(db, session)
    row = query(
        db,
        """SELECT team_id,invited_by FROM lab_invites
                       WHERE id=:id AND user_id=:member AND NOT revoked AND expires_at>clock_timestamp()""",
        id=invitation,
        member=user["id"],
    ).one_or_none()
    if not row:
        raise Denied("invalid_invitation")
    available(db, row.team_id)
    if (
        user["role_code"] != "staff"
        or user["team_id"]
        or not query(
            db,
            """
        SELECT 1 FROM users WHERE id=:id AND role_code='administrator'
        AND verified_at IS NOT NULL AND disabled_at IS NULL
    """,
            id=row.invited_by,
        ).scalar()
    ):
        raise Denied("ineligible")
    query(
        db,
        """INSERT INTO team_memberships(user_id,team_id,granted_by)
                 VALUES (:member,:team,:admin)""",
        member=user["id"],
        team=row.team_id,
        admin=row.invited_by,
    )
    query(db, "UPDATE lab_invites SET revoked=true WHERE id=:id", id=invitation)
    query(db, "UPDATE lab_sessions SET revoked=true WHERE user_id=:member", member=user["id"])


def audit(db, session):
    administrator(actor(db, session))
    return query(db, "SELECT * FROM lab_audit ORDER BY id").mappings().all()
