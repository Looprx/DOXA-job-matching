# Explain DOXA in an interview

Practise answering before reading each model answer. Follow the linked implementation or run the sample to check your explanation. The [two-minute draft](docs/portfolio/README.md) distinguishes assistance from independent work.

## 01 · Sets and Python

1. **How does DOXA avoid rewarding keyword repetition?** [normalize](ai-engine/skill-gap/compare.py) strips and case-folds each nonblank item into a set. One required skill contributes at most one match.
2. **What is the cost?** With short names, building two sets and comparing them takes expected O(n + m) time and space. Sorting the results adds up to O(r log r) time for r unique requirements.
3. **Why might 50% become 66.7% by mistake?** Dividing two matches by the three résumé entries uses the wrong denominator. Inspect the four distinct requirements at the [test case](ai-engine/tests/test_compare.py).

## 02 · Parser, API and React

1. **Why does JavaScript alone fail a Java requirement?** The [parser](ai-engine/resume-parser/extract_skills.py) checks token boundaries and prioritizes longer aliases. JS resolves to JavaScript. Plain substring search would overcount.
2. **A skill reappears after I remove the final chip. What would you debug?** Inspect the request and [effective](ai-engine/doxa_engine/analysis.py). Only None means use detection. A truthiness fallback loses deliberate empty arrays.
3. **What stops an old result from replacing new text?** [useMatch](frontend/src/hooks/useMatch.ts) cancels the previous request and checks its signal before committing state. A component test returns a late response deliberately.
4. **What does 93.75% mean here?** It was micro F1 on 24 hand-labelled synthetic snippets. The [evaluation](docs/ai/evaluation.md) found three false positives and three false negatives. That number cannot predict real applicant outcomes.

## 03 · SQL

1. **How would two simultaneous submissions be handled?** PostgreSQL enforces a unique candidate and job pair. A second write gets a conflict. A read-then-insert check alone could race.
2. **Why did the restore test matter?** Different trigger order exposed a transient dangling reference. [Migration 007](database/postgres/migrations/007_deletion.sql) checks the event parent after cascading changes finish.
3. **What makes the index useful?** The [plan](database/postgres/plan.sql) filters published rows by an exact location and reads the five newest in index order. Substring search has a different access pattern.

## 04 · Product endpoints

1. **How can one job lose skills during pagination?** Applying LIMIT after joining skills can split a vacancy. [search](backend/python-api/app/services/jobs.py) pages jobs first, then joins their skills.
2. **Why use a dedicated reader?** A nonowner sees only published rows under database policies and cannot read private tables. Route filters also hide draft and closed jobs.
3. **Why reference a version?** The applicant selects one immutable résumé at submission. A subsequent private version never replaces a shared document. [Record queries](backend/python-api/app/services/records.py) scope the read by person or company.

## 05 · Privacy

1. **What makes logout immediate?** Each authenticated call checks an unexpired server-side session. Deleting that session invalidates its token on the next request.
2. **How are passwords and tokens handled differently?** Argon2id hashes human passwords. A random opaque bearer token is returned once and only its digest is stored. See [authentication](backend/python-api/app/services/authentication.py).
3. **How do you demonstrate isolation?** [Account tests](backend/python-api/tests/test_auth.py) use two candidates and two employers. Cross-owner records return 404. A candidate attempting a recruiter decision gets 403. A valid recruiter must explicitly choose a permitted transition.
