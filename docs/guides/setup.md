# Local development and recovery

Start with the [README](../../README.md) from an extracted DOXA directory. Select the project’s virtual environment in VS Code using **Python → Select Interpreter**. The explicit Python paths in the quick start work without activating PowerShell scripts. No administrator prompt, login, global npm install or environment file is needed.

## Two-terminal development

The built version runs in one terminal. During interface work, run FastAPI in terminal 1 as in the README. Start Vite in terminal 2 from the same project root.

**Windows PowerShell**

```powershell
npm.cmd --prefix frontend run dev
```

**Linux**

```bash
npm --prefix frontend run dev
```

Open the loopback address on port 5173. Vite proxies API and documentation requests to 127.0.0.1 on 8765. Keep the browser on the Vite origin for hot updates. Ctrl+C stops each process. On an 8 GB laptop, run only these two processes during editing. Shut down the optional lab and other heavy applications before building or running browser tests.

## Troubleshooting

| Symptom | What to inspect |
| --- | --- |
| `py` cannot find 3.12 | Run `py --list` and install Python 3.12 with pip and venv. On Debian or Ubuntu, ensure the matching venv package is available. |
| PowerShell blocks npm scripts | Call `npm.cmd` and `npx.cmd`. Use the explicit venv Python path. No policy changes are needed. |
| No module named app or doxa_engine | Check the current directory and run the README pip command using the same interpreter that starts Uvicorn. Avoid PYTHONPATH edits. |
| The root page returns 404 | Check `frontend/dist/index.html`. Build the client, then restart Uvicorn. API-only startup before a build is supported. |
| Port already in use | Close your earlier process, or start the built server on a different loopback port and open that port. Development proxying uses 8765. |
| A request fails | Check `/health`, then `/docs`. Inspect status and field names. Never paste private bodies or screenshots into an issue. |
| No expected matches | Inspect evidence and section labels, correct the lists, then add a small synthetic test. A scan needs pasted text or separate local OCR. |

## Back up and recover

There is no saved matcher account or report to back up. Keep original documents privately outside the repository. Store a copy of the tracked files, lockfiles and your own unsaved work. A Git bundle includes committed history only.

**Windows PowerShell**

```powershell
git status --short
git bundle create ..\doxa-history.bundle --all
git bundle verify ..\doxa-history.bundle
git clone ..\doxa-history.bundle ..\DOXA-recovery
```

**Linux**

```bash
git status --short
git bundle create ../doxa-history.bundle --all
git bundle verify ../doxa-history.bundle
git clone ../doxa-history.bundle ../DOXA-recovery
```

Use a new destination each time. For a rollback, inspect `git log --oneline` in the recovery copy, run `git switch --detach <known-good-commit>` there, and repeat the README setup and sample tests. Keep the old directory untouched until verification. A source bundle does not contain database records. Use the separate [PostgreSQL guide](postgres.md) for dump and restore. Optional [Compose](docker.md) and [Azure notes](../../infrastructure/cloud/deployment.md) are outside the normal setup.
