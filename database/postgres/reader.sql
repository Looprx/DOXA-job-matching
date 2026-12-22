-- Run as the schema owner AFTER creating a fresh, unprivileged doxa_reader login.
\ir guard.sql
BEGIN;
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT FROM pg_roles
        WHERE rolname = 'doxa_reader' AND rolcanlogin
          AND NOT (rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb)
    ) OR pg_has_role('doxa_reader', current_user, 'MEMBER') THEN
        RAISE EXCEPTION 'Create a dedicated unprivileged doxa_reader first';
    END IF;
END $$;
GRANT USAGE ON SCHEMA doxa TO doxa_reader;
GRANT SELECT ON doxa.jobs, doxa.companies, doxa.skills, doxa.job_requirements TO doxa_reader;
COMMIT;
