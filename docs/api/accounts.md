# Private local API · milestones 04–05

Use synthetic inputs only. Follow the [PostgreSQL guide](../guides/postgres.md) and enable `DOXA_ACCOUNTS_URL`. The default form and file import never call these routes. This mode demonstrates separate API operations, with no login page yet.

## Try a session

1. Open [local Swagger UI](http://127.0.0.1:8765/docs). All paths below start at `/api/v1`. Register with `POST /auth/register` and a JSON object containing `display_name`, `email` and a unique local-only `password` of 12–128 characters. Use an invented address such as `learner@example.org`. Public registration always creates a candidate. Do not reuse a real password.
2. Send only email and password to `POST /auth/login`. The response has `access_token`, `token_type` and `expires_in` (3,600 seconds). Use **Authorize** with the token. Other clients send the Authorization header with Bearer followed by a space and the token. Keep the token private. Do not include it in URLs, logs, screenshots or issue reports.
3. Verify `GET /profiles/me`. Use `PUT /profiles/me` with `{"display_name":"Demo student","location":"Kochi"}`. Use `POST /resumes` with `{"resume_text":"Python, FastAPI, SQL"}`. Remember the returned version ID. This call explicitly saves a version to PostgreSQL.
4. Bookmark with `PUT /saved-jobs/101` twice. Expect one bookmark in `GET /saved-jobs`. The DELETE method on the same ID removes the bookmark.
5. For a local synthetic application, use `POST /applications` with `job_id` 101, your returned `resume_id` and `share_resume` true. The operation records the attached version and an applied event in the lab only. Repeating it returns 409. No employer receives anything.
6. Inspect `GET /applications/{id}`. A candidate can withdraw with `POST /applications/{id}/withdraw`. Verify the event order. `POST /auth/logout` revokes just this token. Try reading the profile again and expect 401. Log in again to continue.
7. `DELETE /profiles/me` permanently erases the signed-in **candidate** and dependent records, including sessions, shared versions and application timelines. Use it only when finished with this test account. Backups are independent copies.

## Optional recruiter exercise

First finish the fixture-count tests. Only a trusted local terminal with the lab database login can provision a synthetic reviewer. With the accounts environment variable set, run `.\.venv\Scripts\python.exe scripts/lab_recruiter.py` in PowerShell or `.venv/bin/python scripts/lab_recruiter.py` on Linux. It creates one Demo Cedarbyte reviewer. It does not elevate an existing account. Log in using the printed email and the password you chose. The seeded people have no password.

Read `GET /recruiter/applications` and `GET /applications/{id}`. A reviewer sees the attached text only for their own company. Record an explicit human choice with `POST /recruiter/applications/{id}/decision` and `{"status":"shortlisted"}` for an applied record. A later interview status records a stage only. Scheduling is planned. See [allowed transitions](../architecture/data-model.md). The role cannot browse private versions, comparison evidence or practice notes.

## Data and security boundaries

- `GET /resumes` lists metadata. `GET /resumes/{id}` and `DELETE /resumes/{id}` require ownership. A shared version cannot be removed individually while referenced. `GET /applications` lists the candidate's application statuses. Private list routes support `page` (1–1000) and `page_size` (1–50) and return arrays.
- Missing or expired sessions give 401, wrong role 403, inaccessible records 404, duplicate or disallowed transitions 409, rejected input 422, authentication throttle 429 and unavailable storage 503. A server-wide limit of 20 password operations per minute protects this single-process lab. Restart resets the counter.
- [Authentication](../../backend/python-api/app/services/authentication.py) uses Argon2id and a fresh opaque random bearer value per login. The database stores its digest and expiry. The [dependency](../../backend/python-api/app/dependencies.py) derives identity and role from the database, and [queries](../../backend/python-api/app/services/records.py) scope reads and actions by user or organization. No ambient authentication cookies are used. Password fields, tokens, résumé bodies and raw exceptions must stay out of logs.
- Use the database role only inside the server. It has access across accounts to perform ownership checks. Do not hand it to clients. This local exercise lacks verified email, recovery, distributed throttling, a production audit trail and an external security review. Use loopback and synthetic data only.

## Practice

Create two synthetic sessions. Save a version as A and request it as B. You should get the same 404 as a nonexistent ID. Hint — inspect the ownership predicate, then run [the rollback-only tests](../../backend/python-api/tests/test_auth.py).

1. Why use a slow password hash? It increases the cost of guessing a human password. A session token is already long and random.
2. What invalidates a token? Deleting the database session or reaching the expiry time. A database lookup per protected request makes immediate logout possible.
3. Why use a transaction? If creating a profile or storing a credential fails, the registration must leave no partial user. A successful response should follow commit.
