-- Fictional rows only. Alembic must supply the tables, role seeds and grants.
-- Stop accidental execution against a regular development cluster.
\set ON_ERROR_STOP on
DO $guard$
BEGIN
    IF current_setting('resolveai.disposable', true) IS DISTINCT FROM 'on'
       OR current_user <> 'resolveai_migrator' OR current_database() <> 'resolveai_dev' THEN
        RAISE EXCEPTION 'Expected the disposable permission test server';
    END IF;
END
$guard$;
INSERT INTO portal.teams (name) VALUES ('Demo');
INSERT INTO portal.users (email, role_code, password_hash, verified_at)
SELECT code || '@example.invalid', code, 'synthetic-test-only', now() FROM portal.roles;
INSERT INTO portal.team_memberships (user_id, team_id, granted_by, started_at, ended_at)
SELECT s.id, t.id, a.id, now() - interval '1 day', now()
FROM portal.users s CROSS JOIN portal.users a CROSS JOIN portal.teams t
WHERE s.role_code = 'staff' AND a.role_code = 'administrator';
