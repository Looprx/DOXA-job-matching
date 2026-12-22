# DOXA

DOXA helps students compare a résumé with a job description and decide what to build next. Paste both texts or import a résumé, inspect the evidence for each detected skill, and correct the lists. DOXA recommends a practical project for each uncovered requirement it recognizes.

The **local matcher** runs without an account, database, GPU, Docker, paid API or external model. It uses a dictionary of 69 skills, explicit matching rules and a catalog of 42 projects. The optional PostgreSQL lab adds job search and account workflows through the API.

[Setup and run](#run-the-web-app) · [Try the sample](#try-the-sample) · [Tests](#run-the-tests) · [Limitations](#current-limitations) · [Roadmap](ROADMAP.md)

![DOXA sample report showing Python and SQL matches and projects for Docker and Git](docs/screenshots/report.png)

## Run the web app

Start in the directory containing this README. Use **Python 3.12** with pip and venv, and **Node.js 24** with npm. The first installation needs internet access. No environment variables or credentials are needed for the default app.

A Git checkout or GitHub source ZIP needs the frontend build below. If you have a separate prebuilt archive containing `frontend/dist/index.html`, you can skip the Node.js and npm steps. FastAPI serves the built app and API together.

### Windows PowerShell

```powershell
py -3.12 --version
node --version
npm.cmd --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -c constraints.txt -e ai-engine -e backend/python-api
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --no-access-log
```

### Linux

```bash
python3 --version
node --version
npm --version
python3 -m venv .venv
.venv/bin/python -m pip install -c constraints.txt -e ai-engine -e backend/python-api
npm --prefix frontend ci
npm --prefix frontend run build
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --no-access-log
```

Open [DOXA](http://127.0.0.1:8765/). The [health endpoint](http://127.0.0.1:8765/health) should return `{"status":"ok"}`. Explore the [interactive API docs](http://127.0.0.1:8765/docs) on the same server.

Press **Ctrl+C** to stop. To restart, run only the Uvicorn command. If the health check works but the home page returns 404, build the frontend and restart Uvicorn. See [development mode and troubleshooting](docs/guides/setup.md) or the [optional Docker guide](docs/guides/docker.md).

## Try the sample

1. Select **Try sample**, then **Compare skills**. The résumé lists Python, FastAPI and SQL. The job requires Python, SQL, Docker and Git.
2. Open **View evidence** to check the source excerpts. Select **Git +** to confirm a skill omitted from the résumé. The original text stays unchanged.
3. Expand the remaining Docker project to see prerequisites, steps, estimated hours, a completion check and an interview question. Use **Edit skills** for other corrections or **Clear** to remove the inputs and report.

| Sample state | Required skills covered | Requirements still missing | Coverage |
| --- | --- | --- | --- |
| Initial comparison | Python, SQL | Docker, Git | 2 of 4 · 50% |
| After confirming Git | Git, Python, SQL | Docker | 3 of 4 · 75% |

**Coverage** counts distinct required skills found or confirmed, divided by all distinct required skills. Repeated mentions count once. Preferred skills stay outside the calculation. With no requirements the API returns `null` and the interface shows a dash. Coverage measures overlap with the listed requirements. It cannot verify competence or predict hiring.

[Comparison form](docs/screenshots/matcher.png) · [Mobile layout](docs/screenshots/mobile.png) · [Corrected report](docs/screenshots/updated.png)

## Run the tests

### Standard-library demo

These two commands work before installing any packages.

**Windows PowerShell**

```powershell
py scripts/demo.py
py ai-engine/tests/test_compare.py
```

**Linux**

```bash
python3 scripts/demo.py
python3 ai-engine/tests/test_compare.py
```

Expect four passing tests. The demo compares the comma-separated [résumé](tests/fixtures/resume.txt) and [job](tests/fixtures/job.txt) fixtures and prints the following JSON.

```json
{"matched": ["python", "sql"], "missing": ["docker", "git"], "coverage_percent": 50.0}
```

### Python, React and browser checks

After the source setup, run these from the project root in a fresh terminal. The test extras include PostgreSQL client libraries. Tests that need a live database skip unless you configure the [test database roles](docs/guides/testing.md#include-the-two-real-database-roles). Playwright starts its own server on port 8795 and uses the built frontend.

**Windows PowerShell**

```powershell
$env:Path = "$PWD\.venv\Scripts;$env:Path"
python -m pip install -c constraints.txt -e ai-engine -e 'backend/python-api[test,postgres]'
python -m pytest -q
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
Set-Location frontend
npx.cmd playwright install chromium
npm.cmd run e2e
Set-Location ..
```

**Linux**

```bash
source .venv/bin/activate
python -m pip install -c constraints.txt -e ai-engine -e 'backend/python-api[test,postgres]'
python -m pytest -q
npm --prefix frontend test
npm --prefix frontend run build
cd frontend
npx playwright install chromium
npm run e2e
cd ..
```

For an installed Chromium, set `CHROMIUM_PATH` to the executable and skip the browser download. The [testing guide](docs/guides/testing.md) covers linting, type checks, accessibility, API checks and the full PostgreSQL suite.

## Project structure

| Directory | Responsibility |
| --- | --- |
| [ai-engine](ai-engine/) | Shared Python parser, set comparison, project recommendations and evaluation. After setup, run `python -m doxa_engine tests/fixtures/resume.txt tests/fixtures/job.txt` in the activated environment for the free-text report. |
| [backend/python-api](backend/python-api/) | FastAPI validation, résumé extraction, comparison, project catalog and optional account APIs. |
| [frontend](frontend/) | React, TypeScript and Vite interface with editable skill lists and a searchable project library. |
| [database/postgres](database/postgres/) | Optional schema migrations, synthetic fixtures, access checks and query-plan exercise. |
| [tests](tests/) | Shared fixtures, CLI and API integration test, and Postman collection. Component and browser tests live in [frontend/tests](frontend/tests/). |

See the [architecture](docs/architecture/overview.md), [API examples](docs/api/endpoints.md) and [current versus planned files](FILE_TREE.md).

## Current limitations

- **Extraction is rule-based and English-focused.** Unfamiliar tools, negation and ambiguous wording can cause missed or incorrect matches. Without clear section headings, check the draft requirements. The [evaluation](docs/ai/evaluation.md) documents errors in five of 24 synthetic examples.
- **File import has limits.** UTF-8 TXT, DOCX and text-based PDFs are supported up to 2 MiB. PDFs are limited to 12 pages. Each input allows 20,000 characters. For scans, encrypted documents or badly ordered text, use [paste mode](docs/guides/uploads.md).
- **The default comparison is stateless.** Text and files go to the DOXA server you run. Uploads may use temporary storage during parsing. The matcher does not retain reports, and refreshing clears corrections. Use synthetic data on shared servers. Read the [privacy notes](docs/architecture/privacy.md).
- **Recruiting features are API-only lab exercises.** Follow the [PostgreSQL guide](docs/guides/postgres.md) to enable [job search](docs/api/jobs.md) or [accounts, résumé versions and application tracking](docs/api/accounts.md). Browser sign-in, role dashboards, vacancy editing and interview scheduling remain planned. The lab is for synthetic records and sends no applications to employers.
- **Verification is local.** Linux and Chromium have been tested. Windows instructions, hosted GitHub Actions and cloud deployment remain unverified. The project has no production security review.

## Learning resources

Start with the [algorithm walkthrough](docs/learning.md), [study plan](docs/study-plan.md) and [interview questions](INTERVIEW.md). Akhilesh supplied the specification and acceptance checks. Codex assisted with implementation, tests and documentation. The [practice ledger](SKILLS.md) tracks independent work separately.
