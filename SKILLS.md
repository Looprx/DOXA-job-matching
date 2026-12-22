# Practice ledger

Status refers to the project evidence. **Independent work confirmed by Akhilesh so far — none recorded.** Codex implemented and tested the features below from the supplied specification. Add your own dated notes after writing, debugging and explaining a change. Keep the test output or a local commit reference.

## Languages and algorithms

| Skill | Feature | File or function | Test or demo | Status | My independent exercise |
| --- | --- | --- | --- | --- | --- |
| Python | Set comparison | [compare](ai-engine/skill-gap/compare.py) | [4 tests](ai-engine/tests/test_compare.py) | Verified | Rebuild normalize with a loop, then a comprehension |
| Text processing | Alias boundaries | [extract_skills](ai-engine/resume-parser/extract_skills.py) | [parser cases](ai-engine/tests/test_parser.py) | Verified with limitations | Test Java vs JS with preferred Docker |
| DSA | Index by skill ID | [recommend](ai-engine/recommendation/recommend_projects.py) | [grouping tests](ai-engine/tests/test_projects.py) | Verified | Compare a scan against lookup by dictionary key |
| SQL | Integrity and joins | [report](database/postgres/report.sql) | [constraints](database/postgres/tests/constraints.sql) | Verified | Explain the zero-count employer after a left join |
| TypeScript | Typed transport | [client](frontend/src/api/client.ts) | npm run typecheck | Verified | Add a typed page count to the library response |
| Java | Placement decisions | Proposed backend/java-service | JUnit boundary tests planned | Planned | Sketch outcomes for exact CGPA and missing data |

## Frameworks and tools

| Skill | Feature | File or function | Test or demo | Status | My independent exercise |
| --- | --- | --- | --- | --- | --- |
| FastAPI and Pydantic | Validation | [schema](backend/python-api/app/schemas/match.py) | [API tests](backend/python-api/tests/test_matches.py) | Verified | Write a failing whitespace test before changing validation |
| React | Editable report | [hook](frontend/src/hooks/useMatch.ts) | [component suite](frontend/tests/MatchReport.test.tsx) | Verified | Trace a cancelled request and explain the state changes |
| SQLAlchemy | Published job filters | [search](backend/python-api/app/services/jobs.py) | [job tests](backend/python-api/tests/test_jobs.py) | Verified in lab | Predict two pages for Python and page size 1 |
| PostgreSQL | Query planning | [plan](database/postgres/plan.sql) | [measurements](docs/architecture/data-model.md) | Verified | Compare exact and substring plans |
| Docker | Optional container | [Dockerfile](infrastructure/docker/api.Dockerfile) | [health check](docs/guides/docker.md) | Local smoke check | Explain why the host port differs |
| Spring Boot | Eligibility | Proposed Java service | Planned | Planned | Write a threshold table before implementation |

## Engineering and evaluation

| Skill | Feature | File or function | Test or demo | Status | My independent exercise |
| --- | --- | --- | --- | --- | --- |
| API security | Session and ownership | [current](backend/python-api/app/dependencies.py) | [auth tests](backend/python-api/tests/test_auth.py) | Verified in lab | Add an assertion for cross-user version access |
| Accessibility | Focus, contrast and text equivalents | [report](frontend/src/pages/MatchReport.tsx) | [Playwright](frontend/tests/candidate.spec.ts) | Automated checks passed | Navigate only with the keyboard and document one problem |
| Evaluation | Micro precision, recall and F1 | [evaluation script](ai-engine/training/evaluate_parser.py) | [24 cases](docs/ai/evaluation.md) | Synthetic only | Recompute F1 from TP, FP and FN |
| Git | Reviewable changes | [conventions](AGENTS.md) | git log and git diff | Local history | Add one failing regression test on a branch |
| ML ranking | TF-IDF baseline | Proposed ai-engine/recommendation | Recall@5 planned | Planned | Label five synthetic jobs before choosing features |
