\ir guard.sql
BEGIN;
SET LOCAL search_path = doxa;
SET LOCAL statement_timeout = '30s';
-- Explicit negative IDs avoid advancing any real identity sequence.
INSERT INTO jobs (id, recruiter_id, company_id, title, description, location, work_mode, status, published_at)
SELECT -n, 3, 1, 'Plan fixture ' || n, 'Synthetic plan test',
       CASE WHEN n % 100 = 0 THEN 'Kochi' ELSE 'Other' END,
       'hybrid', 'published', '2025-01-01 00:00+00'::timestamptz + n * interval '1 minute'
FROM generate_series(1, 12000) AS row(n);
ANALYZE jobs;

\echo 'Control: index and bitmap scans disabled in this transaction'
SET LOCAL enable_indexscan = off;
SET LOCAL enable_bitmapscan = off;
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT id, title FROM jobs WHERE status = 'published' AND location = 'Kochi'
ORDER BY published_at DESC, id DESC LIMIT 5;

\echo 'Normal planner settings'
SET LOCAL enable_indexscan = DEFAULT;
SET LOCAL enable_bitmapscan = DEFAULT;
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT id, title FROM jobs WHERE status = 'published' AND location = 'Kochi'
ORDER BY published_at DESC, id DESC LIMIT 5;

ROLLBACK;
ANALYZE doxa.jobs;
DO $$
BEGIN
    IF (SELECT count(*) FROM doxa.jobs) <> 4 THEN
        RAISE EXCEPTION 'Unexpected fixture count after rollback';
    END IF;
END $$;
\echo 'PASS query plan collected, four synthetic jobs remain'
