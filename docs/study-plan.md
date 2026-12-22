# DOXA study plan · 120 practice sessions

Budget **3–4 hours per session**, or about 360–480 hours altogether. These are estimates. A session can take more than one study day. Repeat a difficult one, record the reason and shift later dates. For existing code, try writing the smallest useful part yourself before comparing it with the implementation. For future work, start with a failing test. Check [ROADMAP.md](../ROADMAP.md) for actual project status.

Try 20 minutes predicting a result and tracing the code, 90 minutes writing one change, 50 minutes testing and debugging, then 20 minutes explaining the result out loud. Use an optional fourth hour for another example or revision. Keep the current example running while you learn the next layer. Use only synthetic records and local services. Run a database, JVM, chat process or model only for the session that needs it.

End each session with a short note in your own words. Record the test or demo, expected and actual results, one bug or trade-off, any help you used and a question to revisit. Record independent practice in [SKILLS.md](../SKILLS.md) only when you have done it yourself.

## 01 · Python comparison and DSA

| Day | Practice | Check your work |
| ---: | --- | --- |
| 1 | Read the fixtures and trace the [demo](../scripts/demo.py) by hand. | Predict Python and SQL before running it. |
| 2 | Write a loop that trims, case-folds and deduplicates values. Rewrite it as a set comprehension. | Both versions handle blanks, whitespace and duplicates identically. |
| 3 | Write the intersection, difference and coverage calculation from memory. | Explain 2 of 4 and the difference between zero and undefined coverage. |
| 4 | Add the independent [comparison exercise](learning.md) and debug a reversed difference. | Run the standalone tests and explain time and space costs. |

## 02 · Parser, projects and first browser experience

| Day | Practice | Check your work |
| ---: | --- | --- |
| 5 | Separate skill identifiers from display names and aliases. | JS and JavaScript produce one identifier. |
| 6 | Try word boundaries on JavaScript, NoSQL, C++, C# and C. | Each input avoids false matches for shorter names. |
| 7 | Test multiword skills and punctuation such as Spring Boot, machine learning and .NET. | Inspect the exact matching evidence. |
| 8 | Trace a labelled job line by line. | Preferred skills stay outside the denominator. |
| 9 | Test unlabelled jobs, unfamiliar terms and a negated mention. | Describe what needs human review and why. |
| 10 | Trace omitted and empty override lists. | Removing the final requirement leaves no percentage. |
| 11 | Write a catalog entry for a gap with a measurable completion check. | A classmate could reproduce the check from the steps. |
| 12 | Group related gaps and try a missing entry and full coverage. | Avoid duplicate projects and invented gaps. |
| 13 | Walk through FastAPI request validation and the OpenAPI schema. | Reproduce a healthy response, a blank field and a size error. |
| 14 | Compare a direct Python call and the sample HTTP request. | Both give identical matches and coverage. |
| 15 | Trace a typed React form through the client to the API. | Check labels, focus and loading feedback using the keyboard. |
| 16 | Change a chip, clear the form and simulate a delayed response. | Older results never overwrite newer choices. |
| 17 | Inspect the sample at desktop and phone widths. Simulate a network error. | The user can retry and read the result without horizontal scrolling. |
| 18 | Run unit, API and component tests, type checking, the build and a browser test. | Demonstrate 50%, confirm Git for 75%, explain the remaining Docker project and clear the report. |

## 03 · PostgreSQL and DBMS

| Day | Practice | Check your work |
| ---: | --- | --- |
| 19 | Draw users, organizations, jobs, requirements and applications with cardinalities. | Name each primary key, foreign key and record owner. |
| 20 | Create a disposable local PostgreSQL database and first versioned migration. | A second migration run leaves the schema unchanged. |
| 21 | Add profile and résumé versions with a documented deletion policy. | Invalid owners fail and unrelated versions survive deletion. |
| 22 | Model jobs, skills and the required or preferred relationship. | A duplicate job and skill pair fails. |
| 23 | Add applications and application history. | Two submissions for one candidate and job cannot create two applications. |
| 24 | Model match snapshots and project progress with explicit retention rules. | Show which data may persist and how a user can remove it. |
| 25 | Seed synthetic candidates, jobs and events with predictable IDs. | Rerunning the seed preserves counts. |
| 26 | Write joins and grouped counts by job and status. | A job with no applications still appears with zero. |
| 27 | Change an application and append an event within one transaction. | A forced error rolls back both changes. |
| 28 | Compare a filtered query before and after an index using EXPLAIN ANALYZE. | Save the plan, row count and timing. Explain why a small table might use a sequential scan. |

## 04 · FastAPI product APIs

Work against test data behind local development boundaries. Keep private routes unavailable to other users until identity and permission checks are in place.

| Day | Practice | Check your work |
| ---: | --- | --- |
| 29 | Map SQLAlchemy models to the existing schema. | One migration history controls schema changes. |
| 30 | Scope a database session to a request and test rollback. | A failed request leaves the next request usable. |
| 31 | Add versioned profile validation and updates. | Reject invalid fields and hide internal columns. |
| 32 | Add résumé version creation and retrieval. | Older versions remain distinct. |
| 33 | Implement job filters and deterministic pagination. | Equal timestamps do not produce duplicate rows across pages. |
| 34 | Add draft and published job details. | A public query excludes drafts. |
| 35 | Connect opted-in snapshots and project progress to the matching service. | Anonymous matching still works without a database. |
| 36 | Add application creation, a permitted transition and timeline retrieval. | Duplicate submissions and invalid transitions produce clear errors. |
| 37 | Exercise the routes with API tests and a local Postman collection. | Document successful, invalid, missing and conflicting requests. |

## 05 · Authentication and privacy

| Day | Practice | Check your work |
| ---: | --- | --- |
| 38 | Draw a role and resource permission matrix including administrator limits. | Identify who may see a submitted résumé and private practice notes. |
| 39 | Use a maintained password hashing library for registration and verification. | No password appears in responses, logs or stored plaintext. |
| 40 | Implement expiring sessions and logout. | Expired and revoked sessions fail. |
| 41 | Configure cookies, allowed origins and CSRF protection for writes. | Reject a state change missing its required protection. |
| 42 | Enforce profile and résumé ownership on the server. | A second synthetic candidate cannot read or delete the first candidate's data. |
| 43 | Scope recruiter actions to organization membership. | A recruiter from another organization is denied. |
| 44 | Restrict officer and administrator access and record sensitive actions. | Audit entries avoid document contents and credentials. |
| 45 | Add login throttling and safe failure messages. | Verify limits and recovery with a controlled clock. |
| 46 | Exercise account deletion and private data cleanup. | Check affected tables, surviving records and revoked access. |

## 06 · Candidate and recruiting workflows

| Day | Practice | Check your work |
| ---: | --- | --- |
| 47 | Test TXT, text-based PDF and DOCX extraction with synthetic files. | Each type produces editable text. |
| 48 | Try oversized, malformed, scanned and encrypted files. | Offer paste mode, explain the failure and check cleanup. |
| 49 | Connect private résumé versions to a candidate profile. | Sharing requires an explicit version choice. |
| 50 | Build role, location, work mode and skill filters. | Combine filters and recover from an empty result. |
| 51 | Save and unsave jobs. | Saving leaves application counts unchanged. |
| 52 | Publish and edit an organization-owned job as a recruiter. | Another organization cannot change it. |
| 53 | Apply to a synthetic job twice in a disposable local database. | One application references only the chosen material. |
| 54 | Review applications as the authorized recruiter. | Private notes and other versions stay hidden. |
| 55 | Capture a human shortlist or rejection decision with a reason. | Changing skill coverage cannot make the decision. |
| 56 | Schedule an interview and record an offer or permitted withdrawal. | The timeline shows actor, time and valid transitions in order. |
| 57 | Build candidate and recruiter dashboards. | Each role sees its own permitted actions. |
| 58 | Define response rates and skill gap counts for a time range. | Include sample sizes and denominators, suppress small groups. |
| 59 | Repeat both journeys in isolated browser sessions. | Check duplicate clicks, refresh, cross-user denial and withdrawal. |

## 07 · Recommendation and search

| Day | Practice | Check your work |
| ---: | --- | --- |
| 60 | Label synthetic résumés, jobs and relevant job pairs. Group near-duplicates. | Split by group before tuning. Keep a held-out set. |
| 61 | Count true positives, false positives and missed skills. | Hand-check precision, recall and F1 for one example. |
| 62 | Implement prefix lookup with a simple scan and a trie. | Compare predictions, time and memory for identical queries. |
| 63 | Compare full sorting with a heap for top-k ranking. | Resolve ties consistently and test fewer than k results. |
| 64 | Rank jobs by an explicit overlap rule and explain matches. | Show ranking separately from requirement coverage. |
| 65 | Fit a scikit-learn TF-IDF vectorizer on the training corpus and use cosine similarity. | Handle unseen words and zero vectors. |
| 66 | Evaluate both ranking methods on identical held-out queries. | Verify Recall@5 by hand for one query and define how empty labels are handled. |
| 67 | Measure latency and peak memory on CPU. Consider small embeddings if resources allow. | Record versions, dataset sizes and errors without private texts. |
| 68 | Show filters and reasons next to results. | Explain which method to use from measurements and synthetic-data limits. |

## 08 · Java placement portal

| Day | Practice | Check your work |
| ---: | --- | --- |
| 69 | Create a small Maven and Spring Boot service. Define ownership of placement data. | Start and stop it independently of the basic demo. |
| 70 | Model a student, company, drive and rule version in Java. | Explain classes, constructors and encapsulation with one example. |
| 71 | Implement a pure eligibility service with readable reasons. | Test branch and graduation year mismatches. |
| 72 | Compare CGPA and backlog limits in JUnit. | Test below, exactly at and above each threshold. |
| 73 | Return manual review for missing information. | An absent grade cannot cause an automatic rejection. |
| 74 | Persist drives and rules with Spring Data JPA and versioned migrations. | A rule change preserves earlier decision context. |
| 75 | Add authorized student record management and rule publishing. | Officers cannot edit another college's records. |
| 76 | Record justified exceptions and schedule changes. | Keep the original decision and authorized override history. |
| 77 | Connect the student view with bounded timeouts. | An unavailable service produces a retry option. |
| 78 | Show department outcomes with minimum group sizes. | Trace one synthetic student's result and reproduce the aggregate denominator. |

## 09 · Grounded answers, interview and coding practice

| Day | Practice | Check your work |
| ---: | --- | --- |
| 79 | Create authorized synthetic placement documents with page or section labels. | List the owner and permitted readers for each document. |
| 80 | Chunk text while preserving document, version and location. | Locate a chunk in its original page or section. |
| 81 | Index local passages and filter access before retrieval. | A second user cannot retrieve a private passage. |
| 82 | Return supported answers with citations and abstain on weak evidence. | Open the cited source and verify the claim. |
| 83 | Test unrelated questions, outdated documents and misleading instructions in text. | Unsupported questions receive an insufficient-evidence response. |
| 84 | Evaluate retrieval with labelled questions and citation checks. | Record failed cases and distinguish retrieval failures from answer errors. |
| 85 | Build a local technical and behavioral question bank for the target roles. | A practice session runs without an external provider. |
| 86 | Create a rubric for clarity, correctness, examples and trade-offs. | Feedback points to evidence and explains its rule-based limits. |
| 87 | Capture a response, improvement and follow-up exercise. | Only the learner can access or remove the response. |
| 88 | Turn confirmed gaps and available hours into a learning plan. | Prerequisites precede dependent exercises and tasks fit the time budget. |
| 89 | Add a DSA task with a hint, sample case and complexity prompt. | Check the sample by hand. Keep submitted code as text. |
| 90 | Save a solution draft and progress privately. | Reload it and verify cross-user denial. |
| 91 | Trace a gap through study, practice and a checkpoint. | Demonstrate citations, abstention, rubric feedback and private progress. |

## 10 · Messaging and notifications

| Day | Practice | Check your work |
| ---: | --- | --- |
| 92 | Define a typed Node.js event contract with version, event ID and conversation ID. | Reject malformed events before processing. |
| 93 | Authenticate the WebSocket connection and authorize conversation membership. | Nonmembers cannot join, send or read. |
| 94 | Persist messages in a single owning service when history is needed. | Paginate without duplicates across equal timestamps. |
| 95 | Handle retries using a stable client message ID. | Replaying one event produces one message. |
| 96 | Reconnect from the last acknowledged event and update presence. | Missed events arrive once and stale presence expires. |
| 97 | Preview local notifications and revoke access on membership change. | An already connected former member loses access. |
| 98 | Run Node and browser tests with mock participants. | Demonstrate isolation and recovery with the chat service offline. |

## 11 · Local reminder automation

| Day | Practice | Check your work |
| ---: | --- | --- |
| 99 | Read synthetic interview times and convert between UTC and local time zones. | Test a date boundary and a daylight-saving change. |
| 100 | Generate reminder previews with fake recipients. | The default run performs no delivery. |
| 101 | Store an idempotency key per reminder version and recipient. | Replaying a run creates no duplicate. |
| 102 | Reschedule, cancel and retry a failed reminder. | Old or cancelled versions never appear in the next preview. |
| 103 | Compare the script with an optional local n8n workflow using mock outputs. | Repeat the preview without credentials or external effects. |

## 12 · Quality, accessibility and performance

| Day | Practice | Check your work |
| ---: | --- | --- |
| 104 | Review a matrix of journeys, roles and failure states. | Each critical permission has an allow and deny case. |
| 105 | Run integration tests with isolated database state. | A second run gives the same outcome. |
| 106 | Exercise candidate and recruiter journeys in Playwright. | Verify retries and stale responses on desktop and mobile. |
| 107 | Navigate forms and results using only a keyboard. | All actions are reachable with visible focus. |
| 108 | Check labels, live errors, zoom, contrast and chart equivalents. | A reader can understand counts without seeing color or charts. |
| 109 | Measure API response times and memory using synthetic inputs of several sizes. | Record sample count, hardware, median and tail latency. |
| 110 | Profile one slow path and change one variable. | Compare before and after on the same workload. |
| 111 | Simulate optional service failures and inspect logs. | Basic comparison survives and logs contain no résumé text or credentials. |

## 13 · Packaging, CI and portfolio

| Day | Practice | Check your work |
| ---: | --- | --- |
| 112 | Recreate the environment from manifests and lockfiles. | Run the demo and tests from a clean checkout. |
| 113 | Verify Windows and Linux instructions on available systems. | Mark unavailable platforms as untested. |
| 114 | Package the API with a health check and resource limits. | Keep a non-container setup available. |
| 115 | Split optional Compose profiles and test shutdown. | The minimum configuration leaves extra services off. |
| 116 | Add lint, formatting, types, tests and builds to CI for runnable services. | Reproduce checks locally and confirm a deliberate local test failure is caught. |
| 117 | Back up a synthetic database, restore into a fresh one and rehearse rollback. | Verify row counts and application behavior after restoration. |
| 118 | Draft an optional cloud deployment, cost and rollback guide. | Review the steps offline without provisioning resources. |
| 119 | Draft project descriptions, résumé bullets and a milestone post locally. | Link each claim to evidence and distinguish assistance from independent work. |
| 120 | Rehearse a two-minute explanation and live sample. | Explain one bug, one design choice, one measured result and one remaining limitation. |
