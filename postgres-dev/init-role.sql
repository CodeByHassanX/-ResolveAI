-- Run only when the dedicated development cluster is first initialized.
DO $setup$
BEGIN
    EXECUTE format(
        'CREATE ROLE developer LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD %L',
        btrim(pg_read_file('/developer/password'), chr(10) || chr(13))
    );
END
$setup$;
GRANT CONNECT ON DATABASE resolveai_dev TO developer;
GRANT USAGE, CREATE ON SCHEMA public TO developer;
