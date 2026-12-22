"""Check parity between the independent CLI entry points and the real API."""

import json
import subprocess
import sys
from pathlib import Path

from app.main import app
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests" / "fixtures"


def run_cli(*args):
    command = [sys.executable, *args]
    return json.loads(subprocess.check_output(command, cwd=ROOT, timeout=10))


def test_from_fixtures_to_corrected_plan():
    resume = FIXTURES / "resume.txt"
    job = FIXTURES / "job.txt"
    baseline = run_cli("scripts/demo.py")
    parsed = run_cli("-m", "doxa_engine", resume, job)
    assert baseline == {
        "matched": ["python", "sql"],
        "missing": ["docker", "git"],
        "coverage_percent": 50.0,
    }
    assert {key: parsed[key] for key in baseline} == baseline
    assert "evidence" not in parsed
    assert parsed["draft"]

    payload = {
        "resume_text": resume.read_text(encoding="utf-8").strip(),
        "job_text": "Required: " + job.read_text(encoding="utf-8").strip(),
    }
    with TestClient(app) as client:
        url = "/api/v1/matches"
        initial = client.post(url, json=payload).json()
        assert {key: initial[key] for key in baseline} == baseline
        assert initial["recommendations"] == parsed["recommendations"]
        assert not initial["draft"]

        corrections = {**payload, "candidate_skills": [*initial["candidate_skills"], "Git"]}
        edited = client.post(url, json=corrections).json()
        assert edited["matched"] == ["git", "python", "sql"]
        assert edited["missing"] == ["docker"]
        assert edited["coverage_percent"] == 75.0
        assert [p["skills"] for p in edited["recommendations"]] == [["docker"]]
        assert edited["detected"] == initial["detected"]
        assert "git" not in edited["evidence"]["resume"]

        # Another comparison cannot inherit edits from a previous request.
        assert client.post(url, json=payload).json() == initial
