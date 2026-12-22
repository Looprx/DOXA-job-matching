-- No automatic login is created for existing seed accounts.
CREATE TABLE credentials (
    user_id bigint PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    password_hash text NOT NULL
);
CREATE TABLE sessions (
    token_digest text PRIMARY KEY,
    user_id bigint NOT NULL REFERENCES credentials(user_id) ON DELETE CASCADE,
    expires_at timestamptz NOT NULL
);
CREATE INDEX sessions_by_owner ON sessions(user_id);
CREATE INDEX expired_sessions ON sessions(expires_at);
CREATE TABLE saved_jobs (
    candidate_id bigint REFERENCES users(id) ON DELETE CASCADE,
    job_id bigint REFERENCES jobs(id) ON DELETE CASCADE,
    saved_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (candidate_id, job_id)
);
-- Only the two fixed triggers need to take row locks on jobs and applications.
-- Both have fixed search_path, no dynamic SQL and enforce the actor and state.
ALTER FUNCTION record_submission() SECURITY DEFINER;
ALTER FUNCTION validate_event() SECURITY DEFINER;
