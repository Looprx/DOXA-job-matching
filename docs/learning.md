# Learn DOXA by tracing one example

Start in the repository root. Use the synthetic sample throughout. Before each run, predict the result on paper. Then compare your prediction with the actual output. Keep one failing example, what caused it and how you fixed it in your own notes. You decide when to mark an exercise as independently practised in [SKILLS.md](../SKILLS.md).

## 01 · Compare two lists

**Problem.** A job lists Python, SQL, Docker and Git. A résumé lists Python, FastAPI and SQL. How much of the job list appears in the résumé? FastAPI is useful, but this job doesn't list it. Counting all three résumé entries would inflate coverage.

### Run the smallest example

On Windows in PowerShell, run

```powershell
py scripts/demo.py
py ai-engine/tests/test_compare.py
```

On Linux, run

```bash
python3 scripts/demo.py
python3 ai-engine/tests/test_compare.py
```

The first command should print

```json
{"matched": ["python", "sql"], "missing": ["docker", "git"], "coverage_percent": 50.0}
```

Follow [the demo](../scripts/demo.py) from top to bottom. `Path(__file__)` locates the script. The two `read_text` calls read [job.txt](../tests/fixtures/job.txt) and [resume.txt](../tests/fixtures/resume.txt). The call to `compare(required, candidate)` returns a Python dictionary. `json.dumps` converts that dictionary to printable JSON.

### Walk through [compare.py](../ai-engine/skill-gap/compare.py)

1. `isinstance(values, str)` checks whether to split a comma-separated string. If the input is already a list, each item represents one skill. Iterating an unsplit string would compare individual characters.
2. Read `{value.strip().casefold() for value in values if value.strip()}` as a loop. Skip entries that are empty after trimming. Remove surrounding whitespace and fold case on the rest. The braces collect distinct values in a **set**. Both `" SQL "` and `"sql"` become one entry.
3. `requirements & skills` finds the intersection. Python and SQL occur in both sets.
4. `requirements - skills` finds the difference. Docker and Git remain. Reversing those operands would answer a different question and return FastAPI.
5. `len(matched)` counts two distinct matches. Divide by four distinct requirements and multiply by 100. `round(..., 1)` keeps one decimal place. An empty requirements set takes the `else None` branch, which becomes JSON `null`. No denominator means no percentage. In contrast, zero matches out of four gives 0%.
6. `sorted(...)` produces predictable lists for JSON, screenshots and tests. A set alone has no promised display order.

**Cost and trade-off.** For short skill names, building two sets of lengths at most *n* and *m* takes O(n + m) time on average and O(n + m) extra space. Sorting the two result groups costs up to O(r log r) for *r* distinct requirements. If names can be arbitrarily long, count the characters read and compared too. Deduplication prevents repeated keywords from raising coverage. It also loses occurrence order and frequency, so record evidence separately.

### Debug a wrong percentage

Run the demo with a VS Code breakpoint on `missing = requirements - skills`. Check `len(requirements)`, `len(skills)` and `len(matched)` in the debugger. Expect 4, 3 and 2. A result of 66.7% for this sample suggests someone divided by the three résumé skills. Step into `normalize` if either input count looks wrong.

### Independent exercise

Add a new test to [test_compare.py](../ai-engine/tests/test_compare.py) with job text `" Git, GIT, , SQL "` and résumé text `"git, Python"`. Write the expected dictionary before calling the function. Hint — count each requirement once. Check for one match (`git`), one missing requirement (`sql`) and 50.0%. Run the test file again. Then explain why adding another `Python` leaves the percentage unchanged.

### Three interview questions

1. **Why choose sets?** They remove duplicates and support direct intersection and difference. Matching membership in an unsorted list repeatedly can take quadratic time.
2. **What makes the result easy to test?** The function only depends on its inputs. It returns sorted values without reading files or printing.
3. **What invariant would you test?** The matched and missing sets must be disjoint, and their union must equal the normalized requirements. This catches missing entries even when the percentage looks right.

## 02 · Turn text into a reviewable report

**Problem.** People write `JS` and `JavaScript` for the same skill. They also use different names for genuinely different skills, such as Java and JavaScript. Plain substring search can produce convincing, wrong results. A résumé can omit a skill that its owner knows. Make every detection open to review.

### Trace a request

After [setup](../README.md), start the app and choose **Try sample**, then **Compare skills**. Open the browser's Network panel and select the POST to `/api/v1/matches`. Use only demo data here, since the panel can display both input texts and their evidence.

```json
{
  "resume_text": "Python, FastAPI, SQL",
  "job_text": "Required: Python, SQL, Docker, Git"
}
```

Follow the data from React to FastAPI and back.

1. React collects the two strings. The API validates the request before analysis. Blank input is an input error. A meaningful job description without recognizable skills is a valid request that needs review.
2. [`analyze`](../ai-engine/doxa_engine/analysis.py) coordinates the work. The [parser](../ai-engine/resume-parser/) uses [aliases](../ai-engine/data/skill_aliases.json) to produce stable identifiers, display names and evidence. `extract_resume` finds Python, FastAPI and SQL. `extract_job` finds four required skills. A clear preferred section stays outside the denominator. Without clear headings, review the draft requirements before relying on the result.
3. The analysis chooses each corrected list when supplied. Otherwise it uses that list's detections. The original text stays available for checking the evidence. A manual addition can have no matching snippet.
4. The same `compare` from milestone 01 calculates 2 of 4, or 50%. [`recommend`](../ai-engine/recommendation/recommend_projects.py) uses the [catalog](../ai-engine/data/project_catalog.json) to suggest packaging the API with Docker and practising a Git review. Related gaps can share a project.
5. The UI renders **Skills found in your résumé** and **Required skills not found**. Check the snippets. Confirm Git and inspect the next response. The job still has four requirements. Coverage rises to 3 of 4, or 75%, and Docker is the only remaining project. **Clear** should remove the report and both inputs.

The percentage describes coverage of the listed requirements using the current selections. It cannot tell whether someone can use a tool well or will get an interview.

### Inspect one detection

In [extract_skills.py](../ai-engine/resume-parser/extract_skills.py), find the pattern that searches for aliases. `re.escape` treats the plus signs in `C++` as literal characters. Trying longer names first helps keep a longer skill intact. The checks on either side of a match prevent a skill such as `Java` from matching the start of `JavaScript`. Follow the match into `_detect`. The dictionary uses the skill ID as a key, so the first snippet for an ID is enough even if the skill occurs ten times. This saves space, but someone reviewing the first snippet might need to read the full input for other mentions.

### Understand the subtle branch

In Python, `None` means no override. An empty list means the reviewer cleared every selection. In the following simplified example, both are false in an `if` condition. Check identity with `is None` to tell them apart.

```python
def choose(detected, corrected=None):
    return detected if corrected is None else corrected


assert choose(["git"]) == ["git"]
assert choose(["git"], []) == []
```

Compare this with `effective` in [analysis.py](../ai-engine/doxa_engine/analysis.py). It also normalizes the reviewer’s entries. The expression `skill := canonicalize(item)` assigns the result to `skill` so Python can check it and reuse it in the same comprehension. In `analyze`, the `*` after the two texts makes further arguments keyword-only. Writing `candidate_skills=[]` makes it clear which list is being cleared.

Each override supplies the **whole replacement list**. Starting from the same two sample texts, change only the field in the first column.

| Change to request | Expected outcome |
| --- | --- |
| Omit the three override fields | 2 of 4, 50% |
| `"candidate_skills": ["python", "fastapi", "sql", "git"]` | 3 of 4, 75% |
| `"candidate_skills": []` | 0 of 4, 0% |
| `"required_skills": []` | No denominator, `coverage_percent` is `null` |

**Debugging.** If removing the last requirement brings it back, check that the browser sent `[]`. If it did, step through `analyze` and look for a fallback like `corrected or detected`. That would bring back an intentionally removed item. If the request was correct and the response was correct, inspect the component state and check whether an older response arrived late.

**Trade-off.** Dictionary rules work offline and let readers inspect a match. They miss new names and can mistake a mention such as “no Docker experience” for positive evidence. Review the snippet and correct the list. A catalog miss deserves an explicit explanation. With no gaps and at least one requirement, a stretch project offers practice without adding a false gap.

### Independent exercise

Try résumé text `JavaScript` with the following job description.

```text
Required: Java, JS
Preferred: Docker
```

Predict the outcome before submitting. Then add a regression test for it in [test_parser.py](../ai-engine/tests/test_parser.py). Hint — inspect the candidate and job lists separately before comparing. Expect JavaScript to match, Java to be missing and Docker to remain preferred. The result should be 1 of 2, or 50%. Run `python -m pytest ai-engine/tests/test_parser.py` in the activated virtual environment.

### Three interview questions

1. **Why keep extraction separate from scoring?** We can correct a missed alias without changing the percentage formula. Both the API and command line can use the same comparison.
2. **How would you diagnose a false match for Java?** Reproduce it with only `JavaScript`, inspect the matched text and check token boundaries. Add a test for both JavaScript alone and Java alongside it.
3. **Why leave preferred skills out?** Their absence shouldn't reduce coverage of the required list. A separate list lets the reviewer spot a misclassified item and move it.

Continue with the [session-by-session study plan](study-plan.md). Use [ROADMAP.md](../ROADMAP.md) to check what is implemented before choosing a practice task.
