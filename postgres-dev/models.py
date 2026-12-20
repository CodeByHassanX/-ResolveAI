"""Account and team mappings. Importing this module never opens a database."""
from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    CheckConstraint, DateTime, ForeignKey, Index, MetaData, Text,
    event, func, inspect, select, true,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, validates


class Base(DeclarativeBase):
    metadata = MetaData(schema="portal")
    type_annotation_map = {datetime: DateTime(timezone=True), str: Text()}


class Role(Base):
    __tablename__ = "roles"
    __table_args__ = (
        CheckConstraint("code IN ('resident', 'staff', 'administrator')",
                        name="valid_role_code"),
    )

    code: Mapped[str] = mapped_column(primary_key=True)
    users: Mapped[list[User]] = relationship(back_populates="role", passive_deletes="all")


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("email = lower(btrim(email)) AND email !~ '[[:space:]]' AND email <> ''",
                        name="normalized_email"),
        CheckConstraint("password_hash ~ '[^[:space:]]'", name="nonempty_hash"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    role_code: Mapped[str] = mapped_column(ForeignKey("portal.roles.code"), default="resident")
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str] = mapped_column(deferred=True)
    verified_at: Mapped[datetime | None]
    disabled_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    role: Mapped[Role] = relationship(back_populates="users")
    memberships: Mapped[list[TeamMembership]] = relationship(
        back_populates="member", foreign_keys="TeamMembership.user_id",
        passive_deletes="all", order_by="TeamMembership.started_at",
    )
    grants: Mapped[list[TeamMembership]] = relationship(
        back_populates="grantor", foreign_keys="TeamMembership.granted_by",
        passive_deletes="all",
    )

    @validates("email")
    def normalize_email(self, key, value):
        return value.strip().lower()


class Team(Base):
    __tablename__ = "teams"
    __table_args__ = (
        CheckConstraint("name ~ '[^[:space:]]' AND name = btrim(name)", name="valid_team_name"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    name: Mapped[str] = mapped_column(unique=True)
    active: Mapped[bool] = mapped_column(server_default=true())
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    memberships: Mapped[list[TeamMembership]] = relationship(
        back_populates="team", passive_deletes="all",
    )

    @validates("name")
    def normalize_name(self, key, value):
        return value.strip()


class TeamMembership(Base):
    __tablename__ = "team_memberships"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    user_id: Mapped[UUID] = mapped_column(ForeignKey("portal.users.id"))
    team_id: Mapped[UUID] = mapped_column(ForeignKey("portal.teams.id"))
    granted_by: Mapped[UUID] = mapped_column(ForeignKey("portal.users.id"))
    started_at: Mapped[datetime] = mapped_column(server_default=func.clock_timestamp())
    ended_at: Mapped[datetime | None] = mapped_column(active_history=True)

    member: Mapped[User] = relationship(back_populates="memberships", foreign_keys=[user_id])
    grantor: Mapped[User] = relationship(back_populates="grants", foreign_keys=[granted_by])
    team: Mapped[Team] = relationship(back_populates="memberships")

    __table_args__ = (
        CheckConstraint("ended_at IS NULL OR ended_at > started_at", name="valid_membership_dates"),
        CheckConstraint("user_id <> granted_by", name="no_self_grant"),
        Index("one_current_team_per_user", user_id, unique=True,
              postgresql_where=ended_at.is_(None)),
    )


@event.listens_for(User, "before_update")
def require_closed_membership(mapper, connection, user):
    if not inspect(user).attrs.role_code.history.has_changes() or user.role_code == "staff":
        return
    # Serialize with the shared account lock acquired when granting membership.
    connection.execute(select(User.id).where(User.id == user.id).with_for_update()).one()
    current = select(TeamMembership.id).where(
        TeamMembership.user_id == user.id, TeamMembership.ended_at.is_(None)
    )
    if connection.scalar(current) is not None:
        raise ValueError("End the current membership before changing the staff role")


@event.listens_for(TeamMembership, "before_insert")
def validate_grant(mapper, connection, membership):
    """Check both account roles and team availability in the caller's transaction."""
    accounts = connection.execute(
        select(User.id, User.role_code)
        .where(User.id.in_([membership.user_id, membership.granted_by]),
               User.disabled_at.is_(None), User.verified_at.is_not(None))
        .order_by(User.id).with_for_update(read=True)
    )
    roles = dict(accounts.all())
    if roles.get(membership.user_id) != "staff":
        raise ValueError("Membership requires verified, enabled staff")
    if roles.get(membership.granted_by) != "administrator":
        raise ValueError("A verified, enabled administrator must grant membership")
    active = connection.scalar(
        select(Team.active).where(Team.id == membership.team_id).with_for_update(read=True)
    )
    if not active:
        raise ValueError("Membership requires an active team")


@event.listens_for(TeamMembership, "before_update")
def preserve_membership(mapper, connection, membership):
    state = inspect(membership)
    for column in mapper.column_attrs:
        if column.key != "ended_at" and state.attrs[column.key].history.has_changes():
            raise ValueError("End the old membership before assigning another team")
    if not state.attrs.ended_at.history.has_changes():
        return
    # A cached object can still appear open after another transaction ended it.
    end = connection.execute(
        select(TeamMembership.ended_at)
        .where(TeamMembership.id == membership.id)
        .with_for_update()
    ).scalar_one()
    if end is not None:
        raise ValueError("An ended membership cannot be changed")


@event.listens_for(TeamMembership, "before_delete")
def reject_membership_deletion(mapper, connection, membership):
    raise ValueError("End the membership to preserve history")
