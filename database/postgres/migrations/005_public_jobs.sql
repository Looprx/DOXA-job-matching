-- Table owners bypass these policies. The optional reader is a separate role.
ALTER TABLE jobs ENABLE ROW LEVEL SECURITY;
CREATE POLICY published_jobs ON jobs FOR SELECT USING (status = 'published');

ALTER TABLE job_requirements ENABLE ROW LEVEL SECURITY;
CREATE POLICY published_requirements ON job_requirements FOR SELECT USING (
    EXISTS (SELECT 1 FROM jobs j WHERE j.id = job_id AND j.status = 'published')
);

ALTER TABLE companies ENABLE ROW LEVEL SECURITY;
CREATE POLICY visible_employers ON companies FOR SELECT USING (
    EXISTS (SELECT 1 FROM jobs j WHERE j.company_id = companies.id AND j.status = 'published')
);

ALTER TABLE skills ENABLE ROW LEVEL SECURITY;
CREATE POLICY visible_skills ON skills FOR SELECT USING (
    EXISTS (SELECT 1 FROM job_requirements r WHERE r.skill_id = skills.id)
);
