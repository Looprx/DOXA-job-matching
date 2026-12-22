# DOXA file map

## What is in the working repository

The tree below contains the 138 tracked files for this checkpoint. Use `git ls-files` to update the inventory after future changes. Local environments, installed packages, test output, caches and the generated frontend/dist directory are ignored. The downloadable ZIP adds that built directory and third-party license notices for the browser assets.

- [Baseline](scripts/demo.py) loads the original hyphenated comparison file directly, so both original commands work without installation. [Setuptools](ai-engine/pyproject.toml) maps the same directories into doxa_engine for normal imports. There is one scoring implementation.
- [Analysis](ai-engine/doxa_engine/analysis.py) is the shared CLI and HTTP entry point. The API has its own [install manifest](backend/python-api/pyproject.toml). The root constraints file pins tested packages.
- The [comparison form](frontend/src/App.tsx) and [library](frontend/src/pages/ProjectLibrary.tsx) share one session. React Router routes are small enough to live in App.tsx. Browser tests are in frontend/tests so the same lockfile resolves Playwright and Vitest.
- [Optional account endpoints](backend/python-api/app/api/v1/candidate.py) share access checks. The first SQL history uses 005 for published-job policies, 006 for accounts and 007 for deletion order. Use the next free version for future tables. Do not reuse proposed numbers.
- [Compose](docker-compose.yml) uses a single demo profile and one multi-stage Dockerfile. Unimplemented services have no empty directories or invalid workflows. The current progress and planned features are in [ROADMAP](ROADMAP.md).

```text
DOXA/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   ├── workflows/
│   │   ├── frontend.yml
│   │   └── python.yml
│   └── pull_request_template.md
├── ai-engine/
│   ├── data/
│   │   ├── __init__.py
│   │   ├── evaluation.json
│   │   ├── project_catalog.json
│   │   └── skill_aliases.json
│   ├── doxa_engine/
│   │   ├── __init__.py
│   │   ├── __main__.py
│   │   └── analysis.py
│   ├── recommendation/
│   │   ├── __init__.py
│   │   └── recommend_projects.py
│   ├── resume-parser/
│   │   ├── __init__.py
│   │   ├── extract_skills.py
│   │   └── normalize.py
│   ├── skill-gap/
│   │   ├── __init__.py
│   │   └── compare.py
│   ├── tests/
│   │   ├── test_compare.py
│   │   ├── test_parser.py
│   │   └── test_projects.py
│   ├── training/
│   │   └── evaluate_parser.py
│   └── pyproject.toml
├── backend/
│   └── python-api/
│       ├── app/
│       │   ├── api/
│       │   │   ├── v1/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── auth.py
│       │   │   │   ├── candidate.py
│       │   │   │   ├── jobs.py
│       │   │   │   ├── matches.py
│       │   │   │   ├── projects.py
│       │   │   │   ├── resumes.py
│       │   │   │   └── router.py
│       │   │   └── __init__.py
│       │   ├── db/
│       │   │   ├── __init__.py
│       │   │   ├── accounts.py
│       │   │   └── session.py
│       │   ├── schemas/
│       │   │   ├── __init__.py
│       │   │   ├── job.py
│       │   │   ├── match.py
│       │   │   └── user.py
│       │   ├── services/
│       │   │   ├── __init__.py
│       │   │   ├── authentication.py
│       │   │   ├── jobs.py
│       │   │   ├── records.py
│       │   │   └── resume_analysis.py
│       │   ├── __init__.py
│       │   ├── dependencies.py
│       │   └── main.py
│       ├── tests/
│       │   ├── test_auth.py
│       │   ├── test_jobs.py
│       │   ├── test_matches.py
│       │   └── test_upload.py
│       └── pyproject.toml
├── database/
│   └── postgres/
│       ├── migrations/
│       │   ├── 001_users.sql
│       │   ├── 002_resumes.sql
│       │   ├── 003_jobs.sql
│       │   ├── 004_applications.sql
│       │   ├── 005_public_jobs.sql
│       │   ├── 006_accounts.sql
│       │   └── 007_deletion.sql
│       ├── seeds/
│       │   ├── demo_jobs.sql
│       │   └── demo_users.sql
│       ├── tests/
│       │   ├── constraints.sql
│       │   └── reader.sql
│       ├── api.sql
│       ├── guard.sql
│       ├── lab.sql
│       ├── migrate.sql
│       ├── plan.sql
│       ├── reader.sql
│       ├── report.sql
│       └── seed.sql
├── docs/
│   ├── ai/
│   │   └── evaluation.md
│   ├── api/
│   │   ├── accounts.md
│   │   ├── endpoints.md
│   │   ├── events.md
│   │   └── jobs.md
│   ├── architecture/
│   │   ├── data-model.md
│   │   ├── overview.md
│   │   └── privacy.md
│   ├── guides/
│   │   ├── docker.md
│   │   ├── postgres.md
│   │   ├── setup.md
│   │   ├── testing.md
│   │   └── uploads.md
│   ├── portfolio/
│   │   └── README.md
│   ├── screenshots/
│   │   ├── matcher.png
│   │   ├── mobile.png
│   │   ├── report.png
│   │   └── updated.png
│   ├── learning.md
│   └── study-plan.md
├── frontend/
│   ├── public/
│   │   └── doxa.svg
│   ├── src/
│   │   ├── api/
│   │   │   ├── client.ts
│   │   │   └── matches.ts
│   │   ├── components/
│   │   │   ├── Editor.tsx
│   │   │   ├── Flight.tsx
│   │   │   ├── NavBar.tsx
│   │   │   ├── Projects.tsx
│   │   │   └── SkillEditor.tsx
│   │   ├── hooks/
│   │   │   └── useMatch.ts
│   │   ├── pages/
│   │   │   ├── MatchReport.tsx
│   │   │   └── ProjectLibrary.tsx
│   │   ├── styles/
│   │   │   ├── global.css
│   │   │   └── theme.css
│   │   ├── types/
│   │   │   └── match.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── tests/
│   │   ├── MatchReport.test.tsx
│   │   └── candidate.spec.ts
│   ├── eslint.config.js
│   ├── index.html
│   ├── package-lock.json
│   ├── package.json
│   ├── playwright.config.ts
│   ├── tsconfig.json
│   └── vite.config.ts
├── infrastructure/
│   ├── cloud/
│   │   └── deployment.md
│   └── docker/
│       └── api.Dockerfile
├── scripts/
│   ├── demo.py
│   ├── lab_recruiter.py
│   └── typecheck.py
├── tests/
│   ├── fixtures/
│   │   ├── job.txt
│   │   └── resume.txt
│   ├── integration/
│   │   └── test_resume_to_match.py
│   └── postman/
│       └── DOXA.postman_collection.json
├── .dockerignore
├── .env.example
├── .gitignore
├── AGENTS.md
├── FILE_TREE.md
├── INTERVIEW.md
├── README.md
├── ROADMAP.md
├── SKILLS.md
├── constraints.txt
├── docker-compose.yml
└── pyproject.toml
```

## Original target layout from the brief

This is the full planning reference. Paths absent from the inventory above are future work or have been consolidated as described. The proposal alone is not evidence of implementation.

```text
DOXA/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   ├── workflows/
│   │   ├── chat.yml
│   │   ├── deploy.yml
│   │   ├── frontend.yml
│   │   ├── java.yml
│   │   └── python.yml
│   └── pull_request_template.md
├── ai-engine/
│   ├── data/
│   │   ├── project_catalog.json
│   │   └── skill_aliases.json
│   ├── interview-ai/
│   │   ├── feedback.py
│   │   ├── questions.py
│   │   └── rubric.json
│   ├── rag/
│   │   ├── chunk.py
│   │   ├── evaluate.py
│   │   ├── generate.py
│   │   ├── index_documents.py
│   │   ├── ingest.py
│   │   └── retrieve.py
│   ├── recommendation/
│   │   ├── embeddings.py
│   │   ├── rank_jobs.py
│   │   └── recommend_projects.py
│   ├── resume-parser/
│   │   ├── extract_skills.py
│   │   ├── extract_text.py
│   │   └── normalize.py
│   ├── skill-gap/
│   │   └── compare.py
│   ├── tests/
│   │   ├── test_compare.py
│   │   ├── test_parser.py
│   │   ├── test_ranking.py
│   │   └── test_retrieval.py
│   └── training/
│       ├── evaluate_ranker.py
│       ├── track_experiment.py
│       └── train_ranker.py
├── automation/
│   ├── n8n/
│   │   ├── application_reminders.json
│   │   └── interview_reminders.json
│   └── scripts/
│       └── seed_demo.py
├── backend/
│   ├── chat-service/
│   │   ├── src/
│   │   │   ├── middleware/
│   │   │   │   └── authenticate.ts
│   │   │   ├── models/
│   │   │   │   ├── Conversation.ts
│   │   │   │   └── Message.ts
│   │   │   ├── socket/
│   │   │   │   ├── chat.ts
│   │   │   │   └── presence.ts
│   │   │   ├── config.ts
│   │   │   └── index.ts
│   │   ├── tests/
│   │   │   └── chat.test.ts
│   │   ├── .env.example
│   │   ├── package.json
│   │   └── tsconfig.json
│   ├── java-service/
│   │   ├── src/
│   │   │   ├── main/
│   │   │   │   ├── java/
│   │   │   │   │   └── io/
│   │   │   │   │       └── doxa/
│   │   │   │   │           └── placement/
│   │   │   │   │               ├── controller/
│   │   │   │   │               │   └── PlacementController.java
│   │   │   │   │               ├── dto/
│   │   │   │   │               │   └── EligibilityRequest.java
│   │   │   │   │               ├── model/
│   │   │   │   │               │   ├── Company.java
│   │   │   │   │               │   └── Student.java
│   │   │   │   │               ├── repository/
│   │   │   │   │               │   └── StudentRepository.java
│   │   │   │   │               ├── service/
│   │   │   │   │               │   └── EligibilityService.java
│   │   │   │   │               └── PlacementApplication.java
│   │   │   │   └── resources/
│   │   │   │       └── application.yml
│   │   │   └── test/
│   │   │       └── java/
│   │   │           └── io/
│   │   │               └── doxa/
│   │   │                   └── placement/
│   │   │                       └── EligibilityServiceTest.java
│   │   └── pom.xml
│   └── python-api/
│       ├── app/
│       │   ├── api/
│       │   │   └── v1/
│       │   │       ├── analytics.py
│       │   │       ├── applications.py
│       │   │       ├── auth.py
│       │   │       ├── interviews.py
│       │   │       ├── jobs.py
│       │   │       ├── knowledge.py
│       │   │       ├── matches.py
│       │   │       ├── notifications.py
│       │   │       ├── practice.py
│       │   │       ├── profiles.py
│       │   │       ├── projects.py
│       │   │       ├── resumes.py
│       │   │       └── router.py
│       │   ├── core/
│       │   │   ├── config.py
│       │   │   ├── logging_config.py
│       │   │   └── security.py
│       │   ├── db/
│       │   │   ├── base.py
│       │   │   └── session.py
│       │   ├── models/
│       │   │   ├── application.py
│       │   │   ├── job.py
│       │   │   ├── match.py
│       │   │   ├── resume.py
│       │   │   └── user.py
│       │   ├── repositories/
│       │   │   ├── applications.py
│       │   │   ├── jobs.py
│       │   │   ├── resumes.py
│       │   │   └── users.py
│       │   ├── schemas/
│       │   │   ├── application.py
│       │   │   ├── job.py
│       │   │   ├── match.py
│       │   │   ├── resume.py
│       │   │   └── user.py
│       │   ├── services/
│       │   │   ├── authentication.py
│       │   │   ├── file_storage.py
│       │   │   ├── job_matching.py
│       │   │   ├── notifications.py
│       │   │   ├── project_planner.py
│       │   │   └── resume_analysis.py
│       │   ├── __init__.py
│       │   ├── dependencies.py
│       │   └── main.py
│       ├── tests/
│       │   ├── conftest.py
│       │   ├── test_auth.py
│       │   ├── test_matches.py
│       │   ├── test_permissions.py
│       │   └── test_upload.py
│       ├── .env.example
│       └── pyproject.toml
├── database/
│   ├── mongodb/
│   │   └── indexes.js
│   ├── postgres/
│   │   ├── migrations/
│   │   │   ├── 001_users.sql
│   │   │   ├── 002_resumes.sql
│   │   │   ├── 003_jobs.sql
│   │   │   ├── 004_applications.sql
│   │   │   ├── 005_matches.sql
│   │   │   └── 006_placements.sql
│   │   └── seeds/
│   │       ├── demo_jobs.sql
│   │       └── demo_users.sql
│   └── redis/
│       └── keys.md
├── docs/
│   ├── ai/
│   │   └── evaluation.md
│   ├── api/
│   │   ├── endpoints.md
│   │   └── events.md
│   ├── architecture/
│   │   ├── data-model.md
│   │   ├── overview.md
│   │   └── privacy.md
│   └── guides/
│       ├── setup.md
│       └── testing.md
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   ├── applications.ts
│   │   │   ├── auth.ts
│   │   │   ├── client.ts
│   │   │   ├── jobs.ts
│   │   │   ├── matches.ts
│   │   │   └── resumes.ts
│   │   ├── components/
│   │   │   ├── Button.tsx
│   │   │   ├── ErrorMessage.tsx
│   │   │   ├── FilePicker.tsx
│   │   │   ├── NavBar.tsx
│   │   │   └── SkillBadge.tsx
│   │   ├── hooks/
│   │   │   ├── useAuth.ts
│   │   │   └── useMatch.ts
│   │   ├── pages/
│   │   │   ├── Admin.tsx
│   │   │   ├── Analytics.tsx
│   │   │   ├── ApplicationTracker.tsx
│   │   │   ├── Chat.tsx
│   │   │   ├── CodingPractice.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Interview.tsx
│   │   │   ├── JobSearch.tsx
│   │   │   ├── KnowledgeAssistant.tsx
│   │   │   ├── LearningPlan.tsx
│   │   │   ├── Login.tsx
│   │   │   ├── MatchReport.tsx
│   │   │   ├── Placement.tsx
│   │   │   ├── Recruiter.tsx
│   │   │   ├── Register.tsx
│   │   │   └── ResumeUpload.tsx
│   │   ├── styles/
│   │   │   ├── global.css
│   │   │   └── theme.css
│   │   ├── types/
│   │   │   ├── job.ts
│   │   │   ├── match.ts
│   │   │   └── user.ts
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── routes.tsx
│   ├── tests/
│   │   └── MatchReport.test.tsx
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── infrastructure/
│   ├── cloud/
│   │   └── deployment.md
│   ├── docker/
│   │   ├── api.Dockerfile
│   │   ├── chat.Dockerfile
│   │   ├── frontend.Dockerfile
│   │   └── placement.Dockerfile
│   ├── monitoring/
│   │   └── prometheus.yml
│   └── nginx/
│       └── default.conf
├── scripts/
│   └── demo.py
├── tests/
│   ├── e2e/
│   │   ├── candidate.spec.ts
│   │   └── recruiter.spec.ts
│   ├── fixtures/
│   │   ├── job.txt
│   │   └── resume.txt
│   ├── integration/
│   │   ├── test_placement.py
│   │   └── test_resume_to_match.py
│   └── postman/
│       └── DOXA.postman_collection.json
├── .env.example
├── .gitignore
├── AGENTS.md
├── FILE_TREE.md
├── INTERVIEW.md
├── README.md
├── ROADMAP.md
├── SKILLS.md
└── docker-compose.yml
```
