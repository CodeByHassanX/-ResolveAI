-- Only for the isolated development cluster. Reapply without rotating logins.
\set ON_ERROR_STOP on
BEGIN;
DO $setup$
BEGIN
    IF current_database() <> 'resolveai_dev' OR current_user <> 'postgres' THEN
        RAISE EXCEPTION 'Expected the development database administrator';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'resolveai_migrator') THEN
        EXECUTE format('CREATE ROLE resolveai_migrator LOGIN PASSWORD %L',
            btrim(pg_read_file('/migrator/password'), chr(10) || chr(13)));
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'resolveai_app') THEN
        EXECUTE format('CREATE ROLE resolveai_app LOGIN PASSWORD %L',
            btrim(pg_read_file('/app/password'), chr(10) || chr(13)));
    END IF;
    IF EXISTS (SELECT FROM pg_roles WHERE rolname IN ('developer','resolveai_app','resolveai_migrator')
               AND (rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls
                    OR EXISTS (SELECT FROM pg_auth_members WHERE member = pg_roles.oid))) THEN
        RAISE EXCEPTION 'Unexpected privileged account or role membership';
    END IF;
END
$setup$;
REVOKE ALL ON DATABASE resolveai_dev FROM PUBLIC, developer, resolveai_app, resolveai_migrator;
GRANT CONNECT ON DATABASE resolveai_dev TO developer, resolveai_app, resolveai_migrator;
GRANT TEMP ON DATABASE resolveai_dev TO developer;
REVOKE ALL ON SCHEMA public FROM PUBLIC, developer, resolveai_app, resolveai_migrator;
CREATE SCHEMA IF NOT EXISTS portal AUTHORIZATION resolveai_migrator;
DO $check$
BEGIN
    IF (SELECT nspowner FROM pg_namespace WHERE nspname = 'portal') <> 'resolveai_migrator'::regrole THEN
        RAISE EXCEPTION 'Unexpected portal owner';
    END IF;
END
$check$;
REVOKE ALL ON SCHEMA portal FROM PUBLIC, developer, resolveai_app;
GRANT USAGE ON SCHEMA portal TO resolveai_app;
-- Future migrations must opt in to individual table, column and function grants.
ALTER DEFAULT PRIVILEGES FOR ROLE resolveai_migrator REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
ALTER ROLE developer IN DATABASE resolveai_dev SET search_path = pg_catalog;
ALTER ROLE resolveai_app IN DATABASE resolveai_dev SET search_path = pg_catalog;
ALTER ROLE resolveai_migrator IN DATABASE resolveai_dev SET search_path = portal;
COMMIT;
