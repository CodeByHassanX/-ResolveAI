"""Create the portal account and team tables and grant reference reads."""
from alembic import op
import sqlalchemy as sa


revision = "0001_accounts_and_teams"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    roles = op.create_table(
        "roles",
        sa.Column("code", sa.Text(), primary_key=True),
        sa.CheckConstraint("code IN ('resident', 'staff', 'administrator')", name="valid_role_code"),
        schema="portal",
    )
    op.bulk_insert(roles, [{"code": code} for code in ("resident", "staff", "administrator")])
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("role_code", sa.Text(), sa.ForeignKey("portal.roles.code"), nullable=False),
        sa.Column("email", sa.Text(), nullable=False, unique=True),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("verified_at", sa.DateTime(timezone=True)),
        sa.Column("disabled_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("email = lower(btrim(email)) AND email !~ '[[:space:]]' AND email <> ''",
                           name="normalized_email"),
        sa.CheckConstraint("password_hash ~ '[^[:space:]]'", name="nonempty_hash"),
        schema="portal",
    )
    op.create_table(
        "teams",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.Text(), nullable=False, unique=True),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("name ~ '[^[:space:]]' AND name = btrim(name)", name="valid_team_name"),
        schema="portal",
    )
    op.create_table(
        "team_memberships",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("portal.users.id"), nullable=False),
        sa.Column("team_id", sa.Uuid(), sa.ForeignKey("portal.teams.id"), nullable=False),
        sa.Column("granted_by", sa.Uuid(), sa.ForeignKey("portal.users.id"), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text("clock_timestamp()")),
        sa.Column("ended_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("ended_at IS NULL OR ended_at > started_at", name="valid_membership_dates"),
        sa.CheckConstraint("user_id <> granted_by", name="no_self_grant"),
        schema="portal",
    )
    op.create_index("one_current_team_per_user", "team_memberships", ["user_id"],
                    unique=True, schema="portal", postgresql_where=sa.text("ended_at IS NULL"))
    op.execute("GRANT SELECT (code) ON portal.roles TO resolveai_app")
    op.execute("GRANT SELECT (id, name, active) ON portal.teams TO resolveai_app")


def downgrade():
    # Dropping the tables also removes their indexes and column grants.
    for table in ("team_memberships", "teams", "users", "roles"):
        op.drop_table(table, schema="portal")
