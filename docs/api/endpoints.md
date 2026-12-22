# DOXA local API

Start the API from the repository root after [setup](../../README.md). No sign-in or database is required for comparison. Use synthetic inputs on shared machines. The API receives both texts and returns short extracts from them, so keep request bodies and responses out of logs, screenshots and shared API histories.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --no-access-log
```

**Linux**

```bash
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --no-access-log
```

Keep this terminal open. Press Ctrl+C to stop. Open [Swagger UI](http://127.0.0.1:8765/docs) to try requests or inspect the generated [OpenAPI JSON](http://127.0.0.1:8765/openapi.json). The docs load their scripts and styles from this server and work offline after installation.

| Method and path | Input | Successful response |
| --- | --- | --- |
| `GET /health` | None | `{"status":"ok"}` |
| `POST /api/v1/matches` | JSON texts and optional edited lists | One report with projects |
| `GET /api/v1/projects` | None | `projects` array and `display_names` dictionary |
| `POST /api/v1/resumes/extract` | Multipart form field `file` | `{"text":"Python, FastAPI, SQL"}` for the résumé fixture |

The catalog accepts optional `skill`, `page` (1–1000) and `page_size` (1–100, default 100). Responses include `total`, `page` and `page_size`. Try `GET /api/v1/projects?skill=JS`. For optional SQL operations see [job queries](jobs.md) and [account records](accounts.md).

## Compare two texts

The smallest example for the browser demo uses `Content-Type: application/json`.

```json
{
  "resume_text": "Python, FastAPI, SQL",
  "job_text": "Required: Python, SQL, Docker, Git"
}
```

In a second terminal, run the sample and add Git without changing the résumé. Only a short summary is printed.

**Windows PowerShell**

```powershell
$url = 'http://127.0.0.1:8765/api/v1/matches'
$data = @{
  resume_text = 'Python, FastAPI, SQL'
  job_text = 'Required: Python, SQL, Docker, Git'
}
$report = Invoke-RestMethod -Method Post -Uri $url -ContentType 'application/json' -Body ($data | ConvertTo-Json)
$report | Select-Object matched, missing, coverage_percent
$data['candidate_skills'] = @($report.candidate_skills) + 'Git'
$updated = Invoke-RestMethod -Method Post -Uri $url -ContentType 'application/json' -Body ($data | ConvertTo-Json)
$updated | Select-Object matched, missing, coverage_percent
```

**Linux**

```bash
url=http://127.0.0.1:8765/api/v1/matches
for body in \
  '{"resume_text":"Python, FastAPI, SQL","job_text":"Required: Python, SQL, Docker, Git"}' \
  '{"resume_text":"Python, FastAPI, SQL","job_text":"Required: Python, SQL, Docker, Git","candidate_skills":["Python","FastAPI","SQL","Git"]}'
do
  curl -fsS "$url" -H 'Content-Type: application/json' --data "$body" |
    python3 -c 'import json, sys; r=json.load(sys.stdin); print({k:r[k] for k in ("matched","missing","coverage_percent")})'
done
```

The first report contains these fields among others.

```json
{
  "candidate_skills": ["fastapi", "python", "sql"],
  "required_skills": ["docker", "git", "python", "sql"],
  "preferred_skills": [],
  "matched": ["python", "sql"],
  "missing": ["docker", "git"],
  "coverage_percent": 50.0,
  "draft": false,
  "warnings": []
}
```

The second response has `matched = ["git", "python", "sql"]`, `missing = ["docker"]` and `coverage_percent = 75.0`. Only the Docker project remains. The initial detections and snippets stay unchanged. A new request containing just the original texts returns 50% again.

### Request rules

- Both text fields are required, even after an edit. Each must contain a non-whitespace character and be at most 20,000 characters. The complete JSON body is limited to 512 KiB.
- Each optional list, `candidate_skills`, `required_skills` or `preferred_skills`, replaces the corresponding detection. Omit a list or use `null` for automatic detection. Send `[]` to clear it. Include all edits you want to keep on every request.
- A list accepts up to 200 nonblank strings, each up to 80 characters after trimming. Aliases such as JS and JavaScript share a single identifier. A skill in both job lists counts once as required. Unknown manual entries can be retained even if no project is available.
- Extra fields are rejected. The request and response schemas are defined in [match.py](../../backend/python-api/app/schemas/match.py).

### Reading the result

| Field | Meaning |
| --- | --- |
| `candidate_skills`, `required_skills`, `preferred_skills` | Current normalized lists after edits |
| `detected` | Original three lists under the same field names |
| `display_names` | Map from stable IDs to readable labels, such as `"sql"` to `"SQL"` |
| `evidence.resume`, `evidence.job` | Map from detected IDs to snippets. Manual additions do not generate evidence. |
| `draft`, `warnings` | A true draft flag asks you to review inferred requirements. Confirm by sending the full `required_skills` array. Warnings describe uncertainty and empty results. |
| `matched`, `missing` | Sorted required IDs present or absent in the candidate list |
| `coverage_percent` | Percentage of distinct required skills found, rounded to one decimal place. Preferred skills stay outside the denominator. |
| `recommendations` | Ordered projects for the current gaps. Related gaps can share a project. |

Coverage measures this list alone. A résumé can omit skills a person has. No hiring decision follows from this percentage. If the required list is empty, division by zero is undefined, so the API returns `null` with an explanation and no projects. A nonempty required list with an empty candidate list gives 0%.

Each recommendation has an `id`, `kind`, `title`, covered `skills`, `why`, `difficulty`, estimated `hours`, `prerequisites`, ordered `steps`, a completion `check`, a practice `question` and suggested `evidence` to publish. Here evidence means work samples. Keep résumé snippets private. A `project` targets the relevant subset of its catalog skills. Full coverage gives a `stretch` task. An unsupported manual gap gives `unavailable` with a reason and empty task details.

## Import a file

Send one multipart form field named `file` up to 2 MiB. The entire multipart body, including headers and boundaries, must fit within 2 MiB plus 16 KiB. UTF-8 TXT, DOCX and text PDFs up to 12 pages are supported. Inspect the extracted text before copying it into `resume_text`. For scanned, encrypted or unreadable documents, paste text directly. See [upload commands and limits](../guides/uploads.md).

## Error handling and checks

A blank job field gives HTTP 422 and this JSON body.

```json
{"detail":"Enter a job description between 1 and 20,000 characters."}
```

HTTP 422 also covers malformed JSON, invalid list entries, unknown fields and unsupported files. HTTP 413 indicates an oversized body or file. Correct the input before retrying. Meaningful text with no recognized requirements is a successful 200 response. If the API is unreachable, check `GET /health` and restart it before resending. Repeating a comparison creates no saved records. API responses use `Cache-Control: no-store`.

Run [API tests](../../backend/python-api/tests/test_matches.py) and the [CLI-to-API integration test](../../tests/integration/test_resume_to_match.py) without starting a server.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pytest -q backend/python-api/tests/test_matches.py tests/integration/test_resume_to_match.py
```

**Linux**

```bash
.venv/bin/python -m pytest -q backend/python-api/tests/test_matches.py tests/integration/test_resume_to_match.py
```

For a live API check, import the [Postman collection](../../tests/postman/DOXA.postman_collection.json) using only its included synthetic inputs. Its `baseUrl` defaults to `http://127.0.0.1:8765`. The optional Newman runner below uses Node and downloads the runner the first time. No Postman account is needed.

```powershell
npx.cmd --yes newman@6.2.3 run tests/postman/DOXA.postman_collection.json
```

```bash
npx --yes newman@6.2.3 run tests/postman/DOXA.postman_collection.json
```
