-- Grant an isolated API role only the operations needed by the local lab.
\ir guard.sql
BEGIN;
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT FROM pg_roles WHERE rolname = 'doxa_api' AND rolcanlogin
        AND NOT (rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb)
    ) OR pg_has_role('doxa_api', current_user, 'MEMBER') THEN
        RAISE EXCEPTION 'Use a dedicated unprivileged doxa_api role';
    END IF;
END $$;
GRANT USAGE ON SCHEMA doxa TO doxa_api;
GRANT SELECT ON doxa.jobs, doxa.companies, doxa.skills, doxa.job_requirements TO doxa_api;
GRANT SELECT, INSERT, DELETE ON doxa.users, doxa.sessions, doxa.resumes, doxa.saved_jobs TO doxa_api;
GRANT SELECT, INSERT ON doxa.credentials, doxa.profiles, doxa.applications, doxa.application_events TO doxa_api;
GRANT UPDATE(display_name, location) ON doxa.profiles TO doxa_api;
COMMIT;
