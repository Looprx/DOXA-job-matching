\ir guard.sql
BEGIN;
SET LOCAL search_path = doxa;
SET LOCAL lock_timeout = '5s';
SELECT pg_advisory_xact_lock(32817, 1);
\ir seeds/demo_users.sql
\ir seeds/demo_jobs.sql
COMMIT;
