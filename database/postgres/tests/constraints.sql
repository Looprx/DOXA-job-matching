\ir ../guard.sql
BEGIN;
SET LOCAL search_path = doxa;
DO $$
BEGIN
    IF (SELECT count(*) FROM schema_migrations) <> 7
        OR (SELECT count(*) FROM jobs) <> 4
        OR (SELECT count(*) FROM users) <> 4
        OR (SELECT count(*) FROM applications) <> 1
        OR (SELECT count(*) FROM job_requirements) <> 8
        OR (SELECT count(*) FROM application_events) <> 2 THEN
        RAISE EXCEPTION 'Unexpected lab counts. Check migrations and demo data';
    END IF;
    -- Each block has its own savepoint. Unexpected success stops the test.
    BEGIN
        INSERT INTO applications (id, candidate_id, job_id, resume_id) VALUES (301, 1, 101, 11);
        RAISE EXCEPTION 'Duplicate application accepted';
    EXCEPTION WHEN unique_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO applications (id, candidate_id, job_id, resume_id) VALUES (301, 2, 101, 11);
        RAISE EXCEPTION 'Another candidate''s resume accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO resumes (id, candidate_id, version, resume_text) VALUES (30, 3, 1, 'Test');
        RAISE EXCEPTION 'Recruiter received a candidate resume';
    EXCEPTION WHEN foreign_key_violation THEN NULL;
    END;

    BEGIN
        UPDATE jobs SET company_id = 2 WHERE id = 101;
        RAISE EXCEPTION 'Recruiter assigned to another company';
    EXCEPTION WHEN foreign_key_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO applications (id, candidate_id, job_id, resume_id) VALUES (301, 2, 103, 12);
        RAISE EXCEPTION 'Draft job accepted';
    EXCEPTION WHEN check_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO application_events (application_id, status, actor_id) VALUES (201, 'interview', 4);
        RAISE EXCEPTION 'Another company recorded an interview';
    EXCEPTION WHEN check_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO application_events (application_id, status, actor_id) VALUES (201, 'offered', 3);
        RAISE EXCEPTION 'Skipped mandatory interview';
    EXCEPTION WHEN check_violation THEN NULL;
    END;

    INSERT INTO application_events (application_id, status, actor_id) VALUES (201, 'interview', 3);
    INSERT INTO application_events (application_id, status, actor_id) VALUES (201, 'offered', 3);
    INSERT INTO applications (id, candidate_id, job_id, resume_id) VALUES (301, 2, 101, 12);
    INSERT INTO application_events (application_id, status, actor_id) VALUES (301, 'withdrawn', 2);

    IF (SELECT array_agg(status ORDER BY step) FROM application_events WHERE application_id = 201)
        IS DISTINCT FROM ARRAY['applied','shortlisted','interview','offered']
        OR (SELECT array_agg(status ORDER BY step) FROM application_events WHERE application_id = 301)
        IS DISTINCT FROM ARRAY['applied','withdrawn'] THEN
        RAISE EXCEPTION 'Incomplete timeline';
    END IF;

    DELETE FROM users WHERE id = 2;
    IF EXISTS (SELECT FROM resumes WHERE candidate_id = 2)
       OR EXISTS (SELECT FROM application_events WHERE application_id = 301)
       OR EXISTS (SELECT FROM profiles WHERE user_id = 2) THEN
        RAISE EXCEPTION 'Incomplete candidate deletion';
    END IF;
END $$;
SET CONSTRAINTS ALL IMMEDIATE;
ROLLBACK;

DO $$
BEGIN
    IF (SELECT count(*) FROM doxa.application_events) <> 2
        OR NOT EXISTS (SELECT FROM doxa.users WHERE id = 2) THEN
        RAISE EXCEPTION 'Rollback failed';
    END IF;
END $$;
\echo 'PASS constraints, actor checks, timelines, deletion and rollback'
