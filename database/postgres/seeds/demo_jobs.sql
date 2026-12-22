INSERT INTO jobs (
    id, recruiter_id, company_id, title, description, location, work_mode, status, published_at
) VALUES
    (101, 3, 1, 'Backend Developer',
     E'Build a placement API.\nRequired: Python, SQL, Docker, Git\nPreferred: FastAPI',
     'Kochi', 'hybrid', 'published', '2026-01-05 09:00+00'),
    (102, 4, 2, 'Machine Learning Engineer',
     E'Rank synthetic job listings.\nRequired: Python, Machine learning\nPreferred: SQL',
     'Bengaluru', 'remote', 'published', '2026-01-08 09:00+00'),
    (103, 3, 1, 'Draft Analyst', 'Unpublished test listing.',
     'Kochi', 'onsite', 'draft', NULL),
    (104, 4, 2, 'Closed Tester', 'Archived test listing.',
     'Bengaluru', 'onsite', 'closed', '2025-11-20 09:00+00')
ON CONFLICT (id) DO NOTHING;

INSERT INTO job_requirements (job_id, skill_id, priority) VALUES
    (101, 'python', 'required'), (101, 'sql', 'required'),
    (101, 'docker', 'required'), (101, 'git', 'required'),
    (101, 'fastapi', 'preferred'),
    (102, 'python', 'required'), (102, 'machine learning', 'required'),
    (102, 'sql', 'preferred')
ON CONFLICT (job_id, skill_id) DO NOTHING;

INSERT INTO applications (id, candidate_id, job_id, resume_id, applied_at) VALUES
    (201, 1, 101, 11, '2026-01-09 09:00+00')
ON CONFLICT (id) DO NOTHING;

-- A fixed example of a human choice. No skill score is consulted.
INSERT INTO application_events (application_id, status, actor_id, occurred_at)
SELECT 201, 'shortlisted', 3, '2026-01-10 09:00+00'
WHERE NOT EXISTS (SELECT FROM application_events WHERE application_id = 201 AND step = 2);
