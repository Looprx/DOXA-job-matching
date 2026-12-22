# Relational model and lab observations

[Setup and restore](../guides/postgres.md) · [One migration history](../../database/postgres/migrate.sql) · [SQL regression checks](../../database/postgres/tests/constraints.sql)

```mermaid
erDiagram
  companies ||--o{ users : employs
  users ||--o| profiles : identifies
  users ||--o| credentials : authenticates
  credentials ||--o{ sessions : authorizes
  users ||--o{ resumes : versions
  resumes ||--o{ resume_skills : lists
  skills ||--o{ resume_skills : identifies
  companies ||--o{ jobs : publishes
  users ||--o{ jobs : manages
  jobs ||--o{ job_requirements : specifies
  skills ||--o{ job_requirements : identifies
  users ||--o{ saved_jobs : bookmarks
  jobs ||--o{ saved_jobs : references
  users ||--o{ applications : submits
  jobs ||--o{ applications : receives
  resumes ||--o{ applications : shares
  applications ||--|{ application_events : records
```

The Python service owns this schema. Migration numbers are immutable. A transaction-scoped advisory lock serializes migration runs. The ledger records each version and filename. The SQL fixtures use reserved IDs below 1000. All changes in the constraint and plan tests roll back. PostgreSQL sequences can still advance during a rollback.

| Migration | Invariant |
| --- | --- |
| 001 | Users have one role and unique normalized email. Only a recruiter can have a company. Profiles use the user ID as their key. |
| 002 | A generated candidate role and composite foreign key enforce résumé ownership. Version numbers are unique per candidate. Many-to-many skill links use the engine's text IDs. Only seed links are populated so far. |
| 003 | A job’s recruiter and company must agree. A skill occurs once per job with a required or preferred priority. |
| 004 | Unique candidate and job prevent reapplication. A composite résumé reference blocks sharing another student's version. Triggers record submission, serialize new events per application and check actor and transition. |
| 005 | Row policies restrict nonowners to published jobs, their requirements, visible companies and skills. The reader has no private table permissions. |
| 006 | Credentials store hashes and sessions store token digests. Bookmarks are independent of application history. Two fixed trigger functions perform their row locks under the schema owner's privileges. Only trusted administrators may create objects in this schema. |
| 007 | Defer the event-to-application reference check so user deletion works regardless of the order in which restored foreign key triggers run. The regression test forces pending checks before rollback. |

Deleting a candidate cascades through profile, credentials, sessions, versions, skill links, bookmarks, applications and events. Deleting an individual shared version fails while an application references it. Employer and job deletion is constrained by references. The candidate can withdraw an active submission. Company recruiters can move applied → shortlisted → interview → offered, or reject an active submission. The latest event supplies the status. No score produces an event.

## Why this index helps

[plan.sql](../../database/postgres/plan.sql) adds 12,000 temporary synthetic jobs to the four fixtures and analyzes the table. It asks for the five newest published jobs with location exactly Kochi. A PostgreSQL 16.2 Linux run observed the following.

| Plan | Rows at scan | Shared buffer hits | Execution |
| --- | ---: | ---: | ---: |
| Index and bitmap scans disabled, sequential scan plus top-N sort | 121 returned, 11,883 discarded | 185 | 1.743 ms |
| Default planner, jobs_open_by_location | 5 returned | 7 | 0.031 ms |

The partial index includes published rows only. Its location prefix selects one range. The remaining columns already follow the required publication time and ID order, so LIMIT can stop early. This is a single warm synthetic comparison with a forced control. Times vary. It does not benchmark the API’s case-insensitive substring filter. The extra index costs storage and write work. The script rolls back the jobs and checks that four remain.

**Practice.** Read [report.sql](../../database/postgres/report.sql) and predict which row disappears if the left join becomes an inner join. Run the changed SELECT in psql without editing the fixture. Demo Rainlens has no January application, so only Demo Cedarbyte should remain. The range is January 2026 UTC, the cohort has two published jobs and one submission. These tiny groups are synthetic teaching data. Never expose equivalent personal statistics.

**Debugging exercise.** A restore used to fail during candidate deletion because clearing the actor and deleting the parent could happen in a different order. Compare migrations 004 and 007 and run both restore checks. Explain why making the foreign key deferred preserves the final invariant.

**Interview checks.** Why use a composite key for the shared résumé? It ties the version to this candidate. Why lock the application row? It prevents concurrent decisions from choosing the same next step. Why preaggregate before joining? A submission with several events must count once.
