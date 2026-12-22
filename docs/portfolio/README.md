# DOXA · Local portfolio drafts

These drafts cover the working comparison demo. Akhilesh supplied the brief, sample and acceptance checks. Codex generated implementation code, tests, synthetic examples and documentation, and ran the checks. Independent coding and debugging by Akhilesh remain unconfirmed. Before using a draft, add a specific change you made yourself, its test and what you learned. Keep the AI assistance disclosure.

## GitHub project description

DOXA is a local résumé and job comparison tool. Review skill matches, correct missed detections and get practical projects for uncovered requirements. Built with Python, FastAPI, React and TypeScript with AI assistance.

## Résumé entry

**DOXA · AI-assisted career planning project**

- A [Python parser](../../ai-engine/resume-parser/extract_skills.py) recognizes 69 skill IDs and separates required skills from preferences.
- A [React and TypeScript report](../../frontend/src/pages/MatchReport.tsx) sends corrections to [FastAPI](../../backend/python-api/app/api/v1/matches.py) and shows the updated requirement coverage.
- A [catalog of 42 projects](../../ai-engine/data/project_catalog.json) maps skill gaps to practical tasks with completion checks and interview questions.

## LinkedIn project description

A résumé can leave out a tool someone uses every day. DOXA lets a student inspect the text behind each match and correct the result. In the sample, confirming Git changes the comparison from two of four requirements to three of four. The remaining project asks the student to package the API with Docker and verify its health endpoint. This AI-assisted learning project uses local dictionary rules and runs without a paid model.

## Milestone post

What happens when a student knows Git but leaves it off their résumé?

In DOXA's sample, the job requires Python, SQL, Docker and Git. The résumé mentions Python and SQL, so the first report shows 50% coverage. Confirm Git and the report shows 75%. Open the evidence and the original text is still there, with no invented Git mention.

That distinction matters. The percentage describes the overlap with a job's listed requirements. A student can review the evidence, correct an omission and choose what to practise next.

The local demo was built with AI assistance. One open problem is teaching the parser to distinguish “react to a change” from experience using React.

## Two-minute interview explanation

**0:00–0:25 · Show the [input screen](../screenshots/matcher.png).** “DOXA helps a student decide what to practise for a particular job. It starts with two texts, a résumé and a job description. The demo runs locally. The project brief defined a concrete sample and expected results. Codex assisted with the implementation and testing.”

**0:25–0:50 · Run the sample.** “The React form sends both texts to FastAPI. Python looks up names in a local dictionary. JS and JavaScript map to one identifier. Java stays separate. The engine keeps a snippet so the student can inspect the match. The job's preferred skills appear separately and don't lower the required coverage.”

**0:50–1:15 · Show the [report](../screenshots/report.png).** “A set removes duplicates. Intersection finds the requirements present in the résumé. Subtracting résumé skills from the requirements gives the gaps. Python and SQL match two of four requirements. FastAPI appears in the résumé, but the job doesn't ask for it. That gives 50%. With no requirements, there's no denominator, so the result has no percentage.”

**1:15–1:40 · Confirm Git.** “Now the student says they know Git. The browser sends a corrected list while keeping the original text. The report changes to three of four. The Git exercise disappears. The remaining Docker project has a concrete test. Run the packaged API, check that its health endpoint returns 200 and repeat the sample comparison.”

**1:40–2:00 · Explain a limitation.** “Dictionary rules are easy to inspect, but context matters. On 24 synthetic snippets, five had mistakes, including the verb ‘react’ being counted as a framework. A useful next step is to test a context rule against fresh examples. Students still need the option to correct the report.”

## Evidence to check before sharing

| Claim | Inspect or reproduce |
| --- | --- |
| Alias handling and distinct requirements | [Alias data](../../ai-engine/data/skill_aliases.json), [parser tests](../../ai-engine/tests/test_parser.py), [set comparison](../../ai-engine/skill-gap/compare.py) |
| Corrections change coverage while preserving detections | [React request handling](../../frontend/src/hooks/useMatch.ts), [CLI and API integration test](../../tests/integration/test_resume_to_match.py), [component tests](../../frontend/tests/MatchReport.test.tsx) |
| Project count, coverage of supported IDs and Docker check | [Recommendation logic](../../ai-engine/recommendation/recommend_projects.py), [catalog tests](../../ai-engine/tests/test_projects.py) |
| Five examples with extraction errors | [Synthetic cases](../../ai-engine/data/evaluation.json), [measured results and limitations](../ai/evaluation.md) |

The catalog describes suggested work. Completing the Docker task or any other recommendation requires separate evidence. Future product features and personal practice are tracked in [ROADMAP.md](../../ROADMAP.md) and [SKILLS.md](../../SKILLS.md).
