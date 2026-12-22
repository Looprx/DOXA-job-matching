# Published vacancies · milestone 04

Use the [PostgreSQL lab](../guides/postgres.md) with `DOXA_DATABASE_URL` set for the read-only login. Without that setting no job routes are mounted. There are two synthetic published vacancies. This is an API exercise. No employer is contacted.

**Windows PowerShell**

```powershell
$api = 'http://127.0.0.1:8765/api/v1'
Invoke-RestMethod "$api/jobs?role=backend&location=Koch&skill=Python&work_mode=hybrid"
Invoke-RestMethod "$api/jobs/101"
```

**Linux**

```bash
curl -fsS 'http://127.0.0.1:8765/api/v1/jobs?role=backend&location=Koch&skill=Python&work_mode=hybrid'
curl -fsS http://127.0.0.1:8765/api/v1/jobs/101
```

The list returns `items`, `total`, `page` and `page_size`. Expect one result, job 101. The detail response includes id, title, company, description, location, work mode, publication time and two skill lists. Python, SQL, Docker and Git are required. FastAPI is preferred.

- Title (`role`) and location use literal case-insensitive substring filters. The skill filter resolves a dictionary alias and checks either priority. Work modes are remote, hybrid and onsite.
- Page numbers start at 1 and stop at 1,000. Page size defaults to 10 and can be 1–50. The order uses newest publication first and descending ID for ties.
- Unknown, draft and closed IDs all return 404. Invalid filters get 422. A failed connection yields 503 without connection details. [Connection setup](../../backend/python-api/app/db/session.py) uses a three-second connection limit, four-second SQL statement timeout and no idle connection pool.

## Follow one query

In [search](../../backend/python-api/app/services/jobs.py), build a fixed set of predicates and pass values as bound parameters. The skill filter uses EXISTS. Count the jobs and select one page in the same read-only transaction. Join every skill for those jobs, then group the rows by job ID in Python. This needs an extra query for the total but keeps each job complete.

**Exercise.** Request `?skill=Python&page_size=1`, then add `&page=2`. Predict both IDs. Hint — inspect the publication dates. Expect 102 then 101 and five skills on 101. Run [test_jobs.py](../../backend/python-api/tests/test_jobs.py).

**Interview practice**

1. Why page before the join? Otherwise five skills can consume five places on a page.
2. Why repeatable read? It gives the count and rows the same snapshot despite concurrent edits.
3. Why escape percent and underscore even with parameter binding? They have special LIKE meanings. Binding separates values from SQL syntax, while escaping makes the search literal.
