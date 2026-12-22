# PostgreSQL lab · optional

Keep the matcher running without a database during ordinary study. For this separate exercise use a fresh local PostgreSQL 16 installation or cluster with the PostgreSQL command-line tools on PATH. All rows are invented. Never use a shared or live database. The lab checks exact sample counts, so use it before adding accounts. The **migrations** can be repeated on an existing lab without reloading fixtures.

## Create the database and roles

Run from the repository root with an administrative local connection. Use fresh strong passwords when prompted. Do not paste them in scripts or commit a password file. On Windows the PostgreSQL installer normally creates the local administrator named postgres. If the binaries are missing from PATH, add the installed PostgreSQL bin directory for the session.

**Windows PowerShell**

```powershell
$env:Path = "C:\Program Files\PostgreSQL\16\bin;$env:Path"
$env:PGHOST = "127.0.0.1"
$env:PGUSER = "postgres"
createdb doxa_lab
createuser --login --no-superuser --no-createdb --no-createrole --pwprompt doxa_reader
createuser --login --no-superuser --no-createdb --no-createrole --pwprompt doxa_api
```

**Linux**

Use a local database administrator. For a distribution configured for peer authentication use the equivalent local administrator session. With password authentication use these commands.

```bash
export PGHOST=127.0.0.1 PGUSER=postgres
createdb doxa_lab
createuser --login --no-superuser --no-createdb --no-createrole --pwprompt doxa_reader
createuser --login --no-superuser --no-createdb --no-createrole --pwprompt doxa_api
```

Role creation is a one-time operation. **Both shells** can now run the following. Stop on any error.

```sh
psql -X -v ON_ERROR_STOP=1 -d doxa_lab -f database/postgres/lab.sql
psql -X -v ON_ERROR_STOP=1 -d doxa_lab -f database/postgres/reader.sql
psql -X -v ON_ERROR_STOP=1 -d doxa_lab -f database/postgres/api.sql
psql -X -v ON_ERROR_STOP=1 -U doxa_reader -d doxa_lab -f database/postgres/tests/reader.sql
```

[lab.sql](../../database/postgres/lab.sql) applies migrations twice and loads the same seeds twice. Expect seven versions, four synthetic users, four jobs, one application and two events. Look for PASS messages for constraints, rollback and the query plan. The January report shows one submission for Demo Cedarbyte and zero for Demo Rainlens. The final reader check permits two published jobs and rejects access to private tables. The scripts use psql relative includes and require psql rather than a generic SQL editor.

For an existing lab apply just the missing versions with `psql -X -v ON_ERROR_STOP=1 -d doxa_lab -f database/postgres/migrate.sql`. Grants are separate. See [relationships, deletion and measurements](../architecture/data-model.md).

## Enable optional APIs

Use a private local libpq password file for the dedicated logins. The Windows path is `%APPDATA%\postgresql\pgpass.conf`. On Linux use `~/.pgpass` with mode 0600. The format is `host:port:database:username:password` with one entry per login. See the [PostgreSQL password file manual](https://www.postgresql.org/docs/current/libpq-pgpass.html). Keep credentials outside this repository. For the following server commands the connection username is explicitly included. Never use an administrator connection in the API.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pip install -c constraints.txt -e ai-engine -e 'backend/python-api[test,postgres]'
$env:DOXA_DATABASE_URL = 'postgresql+psycopg://doxa_reader@127.0.0.1/doxa_lab'
$env:DOXA_ACCOUNTS_URL = 'postgresql+psycopg://doxa_api@127.0.0.1/doxa_lab'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --no-access-log
```

**Linux**

```bash
.venv/bin/python -m pip install -c constraints.txt -e ai-engine -e 'backend/python-api[test,postgres]'
export DOXA_DATABASE_URL='postgresql+psycopg://doxa_reader@127.0.0.1/doxa_lab'
export DOXA_ACCOUNTS_URL='postgresql+psycopg://doxa_api@127.0.0.1/doxa_lab'
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --no-access-log
```

Stop an earlier server first. Open [local API docs](http://127.0.0.1:8765/docs). Omit the accounts variable for read-only search. Variables are read at startup. Ctrl+C stops the app. Start a fresh shell to discard these session variables. Use your normal service manager to stop a dedicated PostgreSQL service after the exercise. See [job search](../api/jobs.md) and [accounts](../api/accounts.md).

## Backup, restore and rollback

Run as the original database owner before a schema change. The dump includes private records and password hashes. Use protected storage outside the repo. Exclude session tokens from the backup. The restore target must be a new empty database on the same cluster with the original roles in place.

**Windows PowerShell**

```powershell
pg_dump -Fc --exclude-table-data=doxa.sessions -f ..\doxa_lab.dump doxa_lab
createdb doxa_restore
pg_restore --exit-on-error -d doxa_restore ..\doxa_lab.dump
```

**Linux**

```bash
pg_dump -Fc --exclude-table-data=doxa.sessions -f ../doxa_lab.dump doxa_lab
createdb doxa_restore
pg_restore --exit-on-error -d doxa_restore ../doxa_lab.dump
```

For the unchanged synthetic dataset, verify in either shell.

```sh
psql -X -v ON_ERROR_STOP=1 -d doxa_restore -f database/postgres/tests/constraints.sql
psql -X -v ON_ERROR_STOP=1 -U doxa_reader -d doxa_restore -f database/postgres/tests/reader.sql
```

For a populated lab, verify counts and access against the saved inventory instead of relying on fixture counts. A failed migration aborts its transaction. To roll back a committed change, point a matching previous code version to the verified restored copy and retain the original intact. Do not delete ledger rows or rewrite an applied migration.
