# DOXA progress and resume point

The [120-session plan](docs/study-plan.md) estimates 3–4 hours per day. Code written with assistance is project progress. [Independent practice](SKILLS.md) remains for Akhilesh to confirm. The original workspace had no repository, baseline files or starter ZIP. The first local commit reconstructs the standard-library example.

| Milestone | Sessions | Status | Evidence and next boundary |
| --- | --- | --- | --- |
| 01 · Sets and Python | 1–4 | Verified | [Four standalone cases](ai-engine/tests/test_compare.py) and both root commands |
| 02 · Text to project plan | 5–18 | Verified | [Browser flow](frontend/tests/candidate.spec.ts), 69 skill IDs, 42 projects, correction, evidence, clear and [evaluation](docs/ai/evaluation.md) |
| 03 · PostgreSQL | 19–28 | Verified in lab | [Seven migrations](database/postgres/migrate.sql), seed replay, transaction rollback, reader restrictions, measured plan and [restore](docs/guides/postgres.md) |
| 04 · Product APIs | 29–37 | Verified first version | [Endpoints](docs/api/endpoints.md), [jobs](docs/api/jobs.md), [profiles, versions and applications](docs/api/accounts.md). Recruiter vacancy editing is still planned. |
| 05 · Authentication and privacy | 38–46 | Verified in local lab | [Role and ownership tests](backend/python-api/tests/test_auth.py), logout, expiry, deletion and local throttle. Production identity, auditing and security review remain open. |
| 06 · Candidate and recruiter | 47–59 | In progress | File import works in the browser. Job search, bookmarks, version sharing, timeline and human decisions work through optional APIs. Role dashboards, vacancy editing and scheduling remain. |
| 07 · Search evaluation | 60–68 | Planned | Label jobs in grouped splits, compare skill overlap and TF-IDF with Recall@5, timing, memory and error notes. Keep ranking separate from coverage. |
| 08 · Java placement | 69–78 | Planned | Separate owner and migrations, published rule versions, exact limits, review for missing data, override audit and JUnit |
| 09 · Practice and retrieval | 79–91 | Planned | Role-specific questions and rubric, saved DSA exercises without execution, study time controls and document-grounded answers with citation and isolation tests |
| 10 · Chat | 92–98 | Planned | Membership checks, reconnect, cursors, duplicate events, retention and Node tests |
| 11 · Reminders | 99–103 | Planned | Mock delivery, time zones, cancellation and idempotency |
| 12 · Quality | 104–111 | In progress | Component, browser, automated accessibility, permissions and extraction checks run. Physical mobile, assistive technology, Windows resource and wider integration tests remain. |
| 13 · Packaging and portfolio | 112–120 | In progress | [Optional Compose](docs/guides/docker.md), local test workflows, [portfolio drafts](docs/portfolio/README.md), [Azure plan](infrastructure/cloud/deployment.md). Hosted CI and cloud rollout unverified. No deployment. |

## Resume here

**Last working command** after [setup](README.md) in PowerShell

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --no-access-log
```

Linux

```bash
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --no-access-log
```

Open the root page, try the sample, compare, confirm Git and clear. Expect 50%, 75%, then no report. [Verification commands and limits](docs/guides/testing.md) give the complete test matrix.

**Current issue.** The browser cannot sign in to the optional account API yet. The form is deliberately independent and only keeps the current session in memory. Rules can fail on unfamiliar terms, ambiguous verbs and negated statements. Inspect the five [known evaluation mistakes](docs/ai/evaluation.md).

**Next 3–4 hours, milestone 06.** Start with a component test for an optional sign-in page that stays hidden in stateless mode. Add an explicit server capability flag, typed auth client and in-memory session hook. Check login → GET profiles/me → logout and a 401 that clears the private view. Do not store tokens in browser storage. Prove the anonymous 50% → 75% flow still passes. Then add candidate job search with bookmarks and an explicit version-sharing confirmation. Keep officer, admin and recruiter navigation hidden until their own journeys work.

There is no technical blocker to the local matcher. Windows verification needs a Windows host. Hosted workflows and deployments have not been run. Do not publish, push, deliver real messages or take paid actions without authorization.
