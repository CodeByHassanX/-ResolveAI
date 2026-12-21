"""Permit one insert-only signup operation, never a caller-supplied role."""
from alembic import op

revision = "0002_resident_signup"
down_revision = "0001_accounts_and_teams"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(r"""
        CREATE FUNCTION portal.register_resident(address text, encoded text)
        RETURNS void LANGUAGE plpgsql SECURITY DEFINER
        SET search_path = pg_catalog, pg_temp
        AS $signup$
        BEGIN
            IF address IS NULL OR length(address) > 254
               OR address !~ '^[^@[:space:]]+@[^@[:space:]]+[.][^@[:space:]]+$'
               OR encoded IS NULL
               OR encoded !~ '^[$]argon2id[$]v=19[$]m=65536,t=3,p=1[$][A-Za-z0-9+/]{22}[$][A-Za-z0-9+/]{43}$'
            THEN
                RAISE EXCEPTION 'Invalid registration input' USING ERRCODE = '22023';
            END IF;
            INSERT INTO portal.users (email, role_code, password_hash)
            VALUES (address, 'resident', encoded)
            ON CONFLICT (email) DO NOTHING;
        END
        $signup$
    """)
    op.execute("REVOKE ALL ON FUNCTION portal.register_resident(text,text) FROM PUBLIC")
    op.execute("GRANT EXECUTE ON FUNCTION portal.register_resident(text,text) TO resolveai_app")


def downgrade():
    # Preserve accounts and password hashes when withdrawing the operation.
    op.execute("DROP FUNCTION portal.register_resident(text,text)")
