-- Run via the isolated database's local administrator socket.
\set ON_ERROR_STOP on
BEGIN;
DO $guard$
BEGIN
    IF current_database() <> 'resolveai_dev' OR current_user <> 'postgres' THEN
        RAISE EXCEPTION 'Wrong environment';
    END IF;
END
$guard$;
SET LOCAL ROLE resolveai_migrator;
CREATE TABLE portal.permission_probe (id integer PRIMARY KEY, status text, private_note text);
INSERT INTO portal.permission_probe VALUES (1, 'open', 'fictional');
ALTER TABLE portal.permission_probe ADD COLUMN reviewed boolean;
CREATE FUNCTION portal.permission_function() RETURNS int LANGUAGE sql AS 'SELECT 1';

SET LOCAL ROLE resolveai_app;
DO $defaults$
BEGIN
    IF has_table_privilege('portal.permission_probe',
                           'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER,MAINTAIN')
       OR has_function_privilege('portal.permission_function()', 'EXECUTE') THEN
        RAISE EXCEPTION 'New objects must be private by default';
    END IF;
END
$defaults$;
SET LOCAL ROLE resolveai_migrator;
GRANT SELECT (id, status), UPDATE (status) ON portal.permission_probe TO resolveai_app;
SET LOCAL ROLE resolveai_app;
UPDATE portal.permission_probe SET status = 'review' WHERE id = 1;
DO $app$
DECLARE
    statement text;
BEGIN
    IF (SELECT status FROM portal.permission_probe WHERE id = 1) IS DISTINCT FROM 'review' THEN
        RAISE EXCEPTION 'Approved update failed';
    END IF;
    FOREACH statement IN ARRAY ARRAY[
        'SELECT private_note FROM portal.permission_probe',
        'UPDATE portal.permission_probe SET private_note = NULL',
        'UPDATE portal.permission_probe SET id = 2',
        'SELECT portal.permission_function()',
        'INSERT INTO portal.permission_probe (id) VALUES (2)',
        'DELETE FROM portal.permission_probe',
        'TRUNCATE portal.permission_probe',
        'ALTER TABLE portal.permission_probe ADD COLUMN forbidden int',
        'DROP TABLE portal.permission_probe',
        'CREATE TABLE portal.forbidden (id int)',
        'CREATE TABLE public.forbidden (id int)',
        'CREATE TEMP TABLE forbidden (id int)',
        'CREATE SCHEMA forbidden'
    ] LOOP
        BEGIN
            EXECUTE statement;
            RAISE EXCEPTION 'Unexpected permission for %', statement;
        EXCEPTION WHEN insufficient_privilege THEN
            NULL;
        END;
    END LOOP;
END
$app$;
SET LOCAL ROLE developer;
CREATE TEMP TABLE developer_probe (id int);
DO $developer$
BEGIN
    BEGIN
        PERFORM id FROM portal.permission_probe;
        RAISE EXCEPTION 'Developer accessed portal';
    EXCEPTION WHEN insufficient_privilege THEN
        NULL;
    END;
END
$developer$;
ROLLBACK;
\echo Permission checks passed. All test objects rolled back.
