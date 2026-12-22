-- Fixture IDs below 1000 are reserved. Ordinary inserts use identity columns.
INSERT INTO companies (id, name) VALUES
    (1, 'Demo Cedarbyte'), (2, 'Demo Rainlens')
ON CONFLICT (id) DO NOTHING;

INSERT INTO users (id, email, role, company_id) VALUES
    (1, 'student-a@example.invalid', 'candidate', NULL),
    (2, 'student-b@example.invalid', 'candidate', NULL),
    (3, 'recruiter-a@example.invalid', 'recruiter', 1),
    (4, 'recruiter-b@example.invalid', 'recruiter', 2)
ON CONFLICT (id) DO NOTHING;

INSERT INTO profiles (user_id, display_name, location) VALUES
    (1, 'Demo Student A', 'Kochi'), (2, 'Demo Student B', 'Bengaluru'),
    (3, 'Demo Recruiter A', 'Kochi'), (4, 'Demo Recruiter B', 'Bengaluru')
ON CONFLICT (user_id) DO NOTHING;

INSERT INTO skills (id, display_name) VALUES
    ('python', 'Python'), ('sql', 'SQL'), ('docker', 'Docker'), ('git', 'Git'),
    ('fastapi', 'FastAPI'), ('machine learning', 'Machine learning')
ON CONFLICT (id) DO NOTHING;

INSERT INTO resumes (id, candidate_id, version, resume_text) VALUES
    (11, 1, 1, 'Python, FastAPI, SQL'), (12, 2, 1, 'Python, Machine learning')
ON CONFLICT (id) DO NOTHING;
INSERT INTO resume_skills (resume_id, skill_id) VALUES
    (11, 'python'), (11, 'fastapi'), (11, 'sql'),
    (12, 'python'), (12, 'machine learning')
ON CONFLICT DO NOTHING;
