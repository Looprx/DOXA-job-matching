-- Execute as doxa_reader. No actual writes or private reads are needed.
\ir ../guard.sql
DO $$
BEGIN
    IF current_user <> 'doxa_reader'
       OR (SELECT array_agg(id ORDER BY id) FROM doxa.jobs) IS DISTINCT FROM ARRAY[101,102]::bigint[]
       OR (SELECT count(*) FROM doxa.job_requirements) <> 8
       OR has_table_privilege('doxa.users', 'SELECT')
       OR has_table_privilege('doxa.resumes', 'SELECT')
       OR has_table_privilege('doxa.application_events', 'SELECT')
       OR has_table_privilege('doxa.applications', 'SELECT')
       OR has_table_privilege('doxa.jobs', 'INSERT,UPDATE,DELETE') THEN
        RAISE EXCEPTION 'Unexpected visible jobs or reader privileges';
    END IF;
END $$;
\echo 'PASS published jobs only, no private table reads, no job writes'
