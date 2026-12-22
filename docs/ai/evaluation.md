# Skill extraction check

The parser made mistakes in **5 of 24 synthetic English snippets**. Of 48 labelled skill entries across résumé, required and preferred lists, it found 45 in the right list. This check measures extraction on a small collection of examples. The percentages below have a different meaning from a student's requirement coverage.

## Repeat the check

After [installing the engine](../../README.md), run from the repository root. No web server or database is needed.

Windows PowerShell

```powershell
.\.venv\Scripts\python.exe ai-engine/training/evaluate_parser.py
```

Linux

```bash
.venv/bin/python ai-engine/training/evaluate_parser.py
```

The [script](../../ai-engine/training/evaluate_parser.py) prints extra and missed skill IDs by case, then quality and resource measurements. It never reads a personal document.

## What counts as correct

An AI assistant wrote [the examples and expected IDs](../../ai-engine/data/evaluation.json) for this check, using the existing skill names and deliberately including difficult cases. The 12 résumé snippets label affirmative mentions of skills or coursework. The 12 job snippets label required and preferred skills separately. Unlabelled job skills use the draft requirements convention. A skill in both sections counts as required. Exclude negations, mentions in links, nontechnical uses and training offered as a benefit. Keep an explicit skill in the expected set even if the dictionary lacks its name.

In each case and list, let **E** be the set of expected IDs and **P** the parser's IDs. Repetitions count once. A true positive (TP) is in both sets. False positives (FP) are in P only. False negatives (FN) are in E only. Getting a skill's section wrong gives one extra prediction in one list and one miss in the other. Micro totals sum the counts before dividing.

| List | TP | FP | FN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Résumé | 20 | 1 | 1 | 95.24% | 95.24% | 95.24% |
| Required | 17 | 2 | 1 | 89.47% | 94.44% | 91.89% |
| Preferred | 8 | 0 | 1 | 100.00% | 88.89% | 94.12% |
| Micro total | 45 | 3 | 3 | 93.75% | 93.75% | 93.75% |

- Precision asks how many predictions were correct. TP / (TP + FP) = 45 / 48.
- Recall asks how many expected entries were recovered. TP / (TP + FN) = 45 / 48.
- F1 balances these rates. 2TP / (2TP + FP + FN) = 90 / 96.

If a denominator is zero, the script reports `undefined`. Correctly empty lists add no positives to these counts.

## Inspect the errors

| Case | Observed mistake | Why it matters |
| --- | --- | --- |
| `feedback` | Counted the verb “react” as React. | An exact word can have a nontechnical meaning. |
| `search-service` | Missed Elasticsearch. | A résumé can include tools outside the dictionary. |
| `inference` | Assigned TensorFlow to required instead of preferred. | “Would be a plus” is a preference even without a heading. |
| `storage` | Included MySQL despite “No prior knowledge … is needed.” | A keyword can occur inside a negated requirement. |
| `events` | Missed Apache Kafka. | Missing a requirement can shrink the denominator. |

As a debugging exercise, inspect `inference`. Manually move TensorFlow to preferred and recalculate the two per-list counts. The required list should lose one false positive. The preferred list should gain one true positive and lose one false negative.

## Timing and limits

One run on Linux x86-64, Python 3.12.14, AMD EPYC 9V74, gave **30.3 µs median** and **140.6 µs 95th percentile** per snippet. The initial scoring pass warmed the parser. The script then timed each parser call with `perf_counter_ns` for 50 passes in file order, 1,200 calls in total. The 95th percentile uses the nearest rank. A separate pass over all 24 snippets with `tracemalloc` measured **5.7 KiB peak additional traced Python allocations**. Inputs and the parser were already loaded. This excludes interpreter startup, existing memory, untraced native allocations, file extraction, web requests and UI rendering. Reruns will vary.

The script rejects duplicate IDs and exact text duplicates after case and whitespace normalization. There was no training or tuning on this collection. The labels come from one author familiar with the rules, with no independent adjudication. Short synthetic examples have limited variety and cannot establish real-world performance. Before comparing new methods, group near-duplicates by source or template and keep each group in one split. If these cases guide changes, retain them as regression examples and reserve a fresh test set. This check does not evaluate ranking, project usefulness or hiring outcomes.
