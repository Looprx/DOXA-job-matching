-- Run with psql. Never edit an applied migration. Append the next block instead.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '20s';
-- Serialize attempted migrations, including first creation of the ledger.
SELECT pg_advisory_xact_lock(32817, 1);
CREATE SCHEMA IF NOT EXISTS doxa;
SET LOCAL search_path = doxa;
CREATE TABLE IF NOT EXISTS schema_migrations (
    version integer PRIMARY KEY,
    filename text UNIQUE NOT NULL,
    applied_at timestamptz NOT NULL DEFAULT now()
);

SELECT NOT EXISTS (SELECT FROM schema_migrations WHERE version = 1) AS pending \gset
\if :pending
    \ir migrations/001_users.sql
    INSERT INTO schema_migrations VALUES (1, '001_users.sql');
\endif
SELECT NOT EXISTS (SELECT FROM schema_migrations WHERE version = 2) AS pending \gset
\if :pending
    \ir migrations/002_resumes.sql
    INSERT INTO schema_migrations VALUES (2, '002_resumes.sql');
\endif
SELECT NOT EXISTS (SELECT FROM schema_migrations WHERE version = 3) AS pending \gset
\if :pending
    \ir migrations/003_jobs.sql
    INSERT INTO schema_migrations VALUES (3, '003_jobs.sql');
\endif
SELECT NOT EXISTS (SELECT FROM schema_migrations WHERE version = 4) AS pending \gset
\if :pending
    \ir migrations/004_applications.sql
    INSERT INTO schema_migrations VALUES (4, '004_applications.sql');
\endif
SELECT NOT EXISTS (SELECT FROM schema_migrations WHERE version = 5) AS pending \gset
\if :pending
    \ir migrations/005_public_jobs.sql
    INSERT INTO schema_migrations VALUES (5, '005_public_jobs.sql');
\endif
SELECT NOT EXISTS (SELECT FROM schema_migrations WHERE version = 6) AS pending \gset
\if :pending
    \ir migrations/006_accounts.sql
    INSERT INTO schema_migrations VALUES (6, '006_accounts.sql');
\endif
SELECT NOT EXISTS (SELECT FROM schema_migrations WHERE version = 7) AS pending \gset
\if :pending
    \ir migrations/007_deletion.sql
    INSERT INTO schema_migrations VALUES (7, '007_deletion.sql');
\endif
COMMIT;
