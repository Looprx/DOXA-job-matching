"""Score labelled synthetic snippets without fitting anything or printing input text."""

import json
import math
import platform
import statistics
import time
import tracemalloc
from collections import Counter
from importlib.resources import files

from doxa_engine.parser import extract_job, extract_resume

REPEATS = 50


def read_cases() -> list[dict]:
    source = files("doxa_engine.data").joinpath("evaluation.json")
    cases = json.loads(source.read_text(encoding="utf-8"))
    ids = {case["id"] for case in cases}
    texts = {" ".join(case["text"].casefold().split()) for case in cases}
    if not cases or len(cases) != len(ids) or len(cases) != len(texts):
        raise ValueError("Expected unique IDs and distinct synthetic examples.")
    for case in cases:
        if case.keys() - {"id", "text"} not in ({"skills"}, {"required", "preferred"}):
            raise ValueError(f"Check the annotation fields for {case['id']}.")
    return cases


def parse(case: dict) -> dict:
    extract = extract_resume if "skills" in case else extract_job
    return extract(case["text"])


def rate(numerator: int, denominator: int) -> str:
    return f"{numerator / denominator:.2%}" if denominator else "undefined"


def evaluate(cases: list[dict]) -> None:
    counts: dict[str, Counter] = {
        slot: Counter() for slot in ("skills", "required", "preferred")
    }
    total: Counter = Counter()
    for case in cases:
        result = parse(case)
        for slot, counter in counts.items():
            if slot not in case:
                continue
            expected, found = set(case[slot]), set(result[slot])
            extra, missed = found - expected, expected - found
            counter.update(tp=len(found & expected), fp=len(extra), fn=len(missed))
            if extra or missed:
                print(f"{case['id']} {slot}: extra={sorted(extra)} missed={sorted(missed)}")
    for counter in counts.values():
        total.update(counter)
    for label, counter in {**counts, "micro": total}.items():
        tp, fp, fn = counter["tp"], counter["fp"], counter["fn"]
        print(
            f"{label}: TP={tp} FP={fp} FN={fn} "
            f"precision={rate(tp, tp + fp)} recall={rate(tp, tp + fn)} "
            f"F1={rate(2 * tp, 2 * tp + fp + fn)}"
        )


def measure(cases: list[dict]) -> None:
    # The untimed scoring pass warms the parser. Time without tracing allocations.
    durations = []
    for _ in range(REPEATS):
        for case in cases:
            start = time.perf_counter_ns()
            parse(case)
            durations.append((time.perf_counter_ns() - start) / 1_000)
    durations.sort()
    p95 = durations[math.ceil(0.95 * len(durations)) - 1]
    print(
        f"{len(durations)} calls: median={statistics.median(durations):.1f} µs p95={p95:.1f} µs"
    )
    tracemalloc.start()
    for case in cases:
        parse(case)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"Peak traced Python allocations for one pass: {peak / 1024:.1f} KiB")


if __name__ == "__main__":
    cases = read_cases()
    print(f"{len(cases)} cases, Python {platform.python_version()}, {platform.system()}")
    evaluate(cases)
    measure(cases)
