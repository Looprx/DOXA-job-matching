\ir guard.sql
-- Fixed synthetic cohort. Aggregate before joining so extra events never inflate counts.
WITH counts AS (
    SELECT job_id, count(*) AS submitted
    FROM doxa.applications
    WHERE applied_at >= '2026-01-01 00:00+00' AND applied_at < '2026-02-01 00:00+00'
    GROUP BY job_id
)
SELECT c.name, j.title, coalesce(a.submitted, 0) AS january_2026_submissions
FROM doxa.jobs j
JOIN doxa.companies c ON c.id = j.company_id
LEFT JOIN counts a ON a.job_id = j.id
WHERE j.status = 'published'
ORDER BY j.id;
