# How a comparison travels through DOXA

The default build needs one browser and one Python process. Vite produces static assets ahead of time. PDF imports briefly start a separate Python worker. No GPU, remote inference, database, account or external font server is required.

```mermaid
flowchart LR
  U[Student] --> UI[React form]
  UI -->|optional upload| E[POST resumes/extract]
  E -->|editable text| UI
  UI -->|texts and replacement lists| V[FastAPI and Pydantic]
  V --> A[doxa_engine.analysis.analyze]
  A --> P[Aliases and section rules]
  P --> S[Distinct skill sets]
  S --> C[compare]
  C --> R[Catalog lookup]
  R -->|coverage, evidence and projects| UI
  UI -->|browse only| L[GET projects]
  L -->|catalog only| UI
  CLI[python -m doxa_engine] --> A
  D[scripts/demo.py] --> C
```

1. [useMatch](../../frontend/src/hooks/useMatch.ts) owns both input texts, optional edits and the current report in memory. Editing a text clears previous results. A new action cancels the prior request. The hook also ignores responses that arrive after cancellation.
2. The [typed client](../../frontend/src/api/matches.ts) sends a same-origin request. In development, Vite proxies API paths to port 8765. In the build, [FastAPI](../../backend/python-api/app/main.py) also serves the static files. The browser sets an 18-second request deadline. Retry repeats the failed action only on request.
3. [Validation](../../backend/python-api/app/schemas/match.py) rejects bad inputs before [analysis](../../ai-engine/doxa_engine/analysis.py). The local parser uses Unicode normalization, alias boundaries, section headings and conservative short-token rules. It records one bounded excerpt per detected skill and source. The user can replace each list independently. A confirmed skill never creates a fabricated quote.
4. [Comparison](../../ai-engine/skill-gap/compare.py) counts distinct requirements. The [recommender](../../ai-engine/recommendation/recommend_projects.py) uses an index from skill ID to project. It groups gaps without counting preferred skills, sorts indirectly through sorted missing IDs, and returns a fresh copy to avoid cross-request edits. Unknown corrections remain visible.
5. The [report](../../frontend/src/pages/MatchReport.tsx) shows percentage and counts in text, editable lists, source excerpts and an ordered plan. The [library](../../frontend/src/pages/ProjectLibrary.tsx) uses the separate catalog route. Navigating between the two retains session state until refresh or Clear.

## Ownership and boundaries

| Owner | Current boundary | Later responsibility |
| --- | --- | --- |
| React | Input, review, navigation and errors | Role-specific screens after server-side controls |
| Python API | Stateless analysis, catalog, import, optional job queries and [account operations](../api/accounts.md) | Recruiter vacancy writes, scheduling and dashboard APIs |
| Python engine | Pure local comparison and JSON data | Measured search, interviews and retrieval |
| PostgreSQL | Isolated [learning schema](data-model.md) with one migration history | Relational constraints and history for product APIs |
| Java placement service | Planned | Own a separate placement schema and its migrations, publish decisions with rule versions |
| Node chat | Planned | Validate membership per operation and own message persistence |
| Reminder worker | Planned | Consume events idempotently, start with local previews |

The default matcher makes no further network calls. There is no cross-service transaction or shared table writer. The database lab never receives text from the form. See [endpoint details](../api/endpoints.md), [privacy](privacy.md) and [event proposals](../api/events.md).
