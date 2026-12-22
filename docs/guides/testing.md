# Repeat the checks

Start in the repository root after the [basic setup](../../README.md). Use Python 3.12, Node 24 and a disposable PostgreSQL 16 lab for the optional tests. The test install includes PostgreSQL client libraries for type checking. A running database is optional. The default web build needs neither the test nor the database extras.

## Windows PowerShell

```powershell
py scripts/demo.py
py ai-engine/tests/test_compare.py
$env:Path = "$PWD\.venv\Scripts;$env:Path"
python -m pip install -c constraints.txt -e ai-engine -e 'backend/python-api[test,postgres]'
python -m pip check
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
python scripts/typecheck.py
python ai-engine/training/evaluate_parser.py
Set-Location frontend
npm.cmd ci
npm.cmd run lint
npm.cmd run format:check
npm.cmd run typecheck
npm.cmd test
npm.cmd run build
npx.cmd playwright install chromium
npm.cmd run e2e
Set-Location ..
```

## Linux

```bash
python3 scripts/demo.py
python3 ai-engine/tests/test_compare.py
source .venv/bin/activate
python -m pip install -c constraints.txt -e ai-engine -e 'backend/python-api[test,postgres]'
python -m pip check
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
python scripts/typecheck.py
python ai-engine/training/evaluate_parser.py
cd frontend
npm ci
npm run lint
npm run format:check
npm run typecheck
npm test
npm run build
npx playwright install chromium
npm run e2e
cd ..
```

If you have a compatible Chromium installed, skip its download. Before the browser tests, set `$env:CHROMIUM_PATH` to its full executable path in PowerShell or run `export CHROMIUM_PATH=/usr/bin/chromium` on Linux. The Playwright configuration launches its own local FastAPI server on 8795 using the first Python on PATH. Keep that port free. Rebuild first to avoid stale assets. The Python type-check script builds the engine package into a temporary location because mypy cannot follow the editable mappings for the original hyphenated folders. This step can contact the package index for build dependencies.

## Include the two real database roles

Follow the [PostgreSQL lab](postgres.md) first, including the grants. With the two optional connection variables set in your test shell, use the following from the project root. Keep the dedicated synthetic data intact. The account tests run in transactions that roll back. Identity counters can advance.

**Windows PowerShell**

```powershell
$env:DOXA_TEST_DATABASE_URL = $env:DOXA_DATABASE_URL
$env:DOXA_TEST_ACCOUNTS_URL = $env:DOXA_ACCOUNTS_URL
.\.venv\Scripts\python.exe -m pytest -q
```

**Linux**

```bash
export DOXA_TEST_DATABASE_URL="$DOXA_DATABASE_URL"
export DOXA_TEST_ACCOUNTS_URL="$DOXA_ACCOUNTS_URL"
.venv/bin/python -m pytest -q
```

## Results recorded on Linux

| Check | Observed result |
| --- | --- |
| Standard library | 4 passed. Original 50.0 result. These tests also run inside pytest. |
| Python with PostgreSQL 16.2 | 87 passed, 124 subtests passed, zero skipped |
| Second venv with test dependencies only | 79 passed, 8 database-related skips, 124 subtests passed |
| Python tooling | Dependency consistency, Ruff lint and formatting, mypy on 47 source files passed |
| SQL | Migration and seed replay, constraints, role denial, transition order, rollback, query plan, backup and restore checks passed |
| Frontend | 7 React tests passed, TypeScript, ESLint, Prettier and production build passed |
| Browser | 8 Playwright tests passed in Chromium, four scenarios each on desktop and emulated mobile |
| HTTP | Seven Newman requests and assertions passed with synthetic data. See [Postman commands](../api/endpoints.md). |
| Container | Demo profile validated. Managed builds used a temporary trust bundle for npm and pip. Health and sample comparison passed. |

The browser tests cover editable reports, file import, evidence, retry-independent navigation, keyboard help, width checks from 320 through 1440 and automated axe checks in both themes. The contrast failure on the original privacy note was fixed. Automated scans cannot establish full accessibility. Test with a real screen reader and physical mobile device next. React tests separately simulate retries, cancellation and stale responses. The tests do not call any hiring service.

Only Linux was executed. Windows commands, GitHub-hosted workflows, actual low-memory Windows performance and any cloud deployment remain unverified. The [parser evaluation](../ai/evaluation.md) describes its own synthetic dataset and errors.

## Manual browser check

Use the sample, verify the two exact matches and two project details, confirm Git, and clear. Try blanks, unlabelled job text, preferred-only requirements, unsupported text and full coverage. Tab through every control, use Enter on a drawer and Escape on the help dialog. For a recovery test in Vite development mode, stop only the API, compare, then restart it and select Retry. Keep diagnostics free of real document content.
