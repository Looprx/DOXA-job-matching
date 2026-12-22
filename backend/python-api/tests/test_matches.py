"""Public HTTP contracts using only synthetic data, without a live server."""

import logging

import pytest
from app.main import app
from fastapi.testclient import TestClient

MATCH = "/api/v1/matches"
SAMPLE = {
    "resume_text": "Python, FastAPI, SQL",
    "job_text": "Required: Python, SQL, Docker, Git",
}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as session:
        yield session


def test_health_and_local_documentation(client):
    assert client.get("/health").json() == {"status": "ok"}
    docs = client.get("/docs")
    assert docs.status_code == 200
    for asset in ["/docs-assets/swagger-ui-bundle.js", "/docs-assets/swagger-ui.css"]:
        assert asset in docs.text
        assert client.get(asset).status_code == 200
    schema = client.get("/openapi.json").json()
    operation = schema["paths"][MATCH]["post"]
    assert {"200", "413", "422"} <= operation["responses"].keys()
    assert set(schema["components"]["schemas"]["MatchRequest"]["required"]) == {
        "resume_text",
        "job_text",
    }


def test_exact_sample_and_catalog(client):
    response = client.post(MATCH, json=SAMPLE)
    assert response.status_code == 200
    report = response.json()
    assert report["matched"] == ["python", "sql"]
    assert report["missing"] == ["docker", "git"]
    assert report["coverage_percent"] == 50.0
    assert report["required_skills"] == ["docker", "git", "python", "sql"]
    assert report["candidate_skills"] == ["fastapi", "python", "sql"]
    assert report["preferred_skills"] == []
    assert report["draft"] is False
    assert report["warnings"] == []
    assert "Python" in report["evidence"]["resume"]["python"]
    assert "Docker" in report["evidence"]["job"]["docker"]
    assert report["display_names"]["sql"] == "SQL"

    catalog = client.get("/api/v1/projects").json()
    by_id = {project["id"]: project for project in catalog["projects"]}
    plan = report["recommendations"]
    assert [project["skills"] for project in plan] == [["docker"], ["git"]]
    for project in plan:
        assert by_id[project["id"]]["title"] == project["title"]
        assert project["kind"] == "project"
        assert project["hours"] > 0
        assert project["steps"] and project["check"] and project["evidence"]


def test_preferred_skills_and_aliases(client):
    payload = {
        **SAMPLE,
        "job_text": "Required: Python, JS, JavaScript, SQL\nPreferred: FastAPI, Git",
    }
    report = client.post(MATCH, json=payload).json()
    assert report["required_skills"] == ["javascript", "python", "sql"]
    assert report["preferred_skills"] == ["fastapi", "git"]
    assert report["coverage_percent"] == 66.7
    assert report["missing"] == ["javascript"]
    cleared = client.post(MATCH, json={**payload, "preferred_skills": []}).json()
    assert cleared["preferred_skills"] == []
    assert cleared["detected"]["preferred_skills"] == ["fastapi", "git"]
    assert cleared["coverage_percent"] == 66.7


def test_draft_can_be_confirmed_and_completed(client):
    payload = {**SAMPLE, "job_text": "Python, Docker"}
    draft = client.post(MATCH, json=payload).json()
    assert draft["draft"] is True
    assert draft["required_skills"] == ["docker", "python"]
    confirmed = client.post(
        MATCH, json={**payload, "required_skills": [" Python ", "PYTHON"]}
    ).json()
    assert confirmed["draft"] is False
    assert not any("draft" in note.casefold() for note in confirmed["warnings"])
    assert confirmed["required_skills"] == ["python"]
    assert confirmed["coverage_percent"] == 100.0
    assert confirmed["missing"] == []
    assert [p["kind"] for p in confirmed["recommendations"]] == ["stretch"]


def test_empty_candidate_override_keeps_original_evidence(client):
    report = client.post(MATCH, json={**SAMPLE, "candidate_skills": []}).json()
    assert report["candidate_skills"] == report["matched"] == []
    assert report["coverage_percent"] == 0.0
    assert report["missing"] == report["required_skills"]
    assert "python" in report["detected"]["candidate_skills"]
    assert "Python" in report["evidence"]["resume"]["python"]


@pytest.mark.parametrize(
    "changes",
    [
        {"required_skills": []},
        {"job_text": "Preferred: Docker and Git"},
        {"job_text": "Organize community outreach workshops."},
    ],
)
def test_no_requirements_is_explained(client, changes):
    response = client.post(MATCH, json={**SAMPLE, **changes})
    assert response.status_code == 200
    report = response.json()
    assert report["required_skills"] == report["matched"] == report["missing"] == []
    assert report["coverage_percent"] is None
    assert report["recommendations"] == []
    assert any("coverage" in note.casefold() for note in report["warnings"])


def test_manual_unknown_requirement_is_retained(client):
    report = client.post(MATCH, json={**SAMPLE, "required_skills": ["SyntheticQX"]}).json()
    assert report["missing"] == ["syntheticqx"]
    assert report["recommendations"][0]["kind"] == "unavailable"
    assert report["recommendations"][0]["skills"] == report["missing"]


@pytest.mark.parametrize(
    ("field", "invalid"),
    [
        ("resume_text", "  \t"),
        ("job_text", ""),
        ("resume_text", "X" * 20_001),
        ("job_text", "Y" * 20_001),
        ("preferred_skills", ["  "]),
        ("candidate_skills", ["a" * 81]),
        ("required_skills", ["Git"] * 201),
        ("candidate_skills", "Python"),
        ("unknown", True),
    ],
    ids=[
        "blank-resume",
        "blank-job",
        "long-resume",
        "long-job",
        "blank-skill",
        "long-skill",
        "too-many",
        "wrong-type",
        "extra-field",
    ],
)
def test_reject_malformed_fields(client, field, invalid):
    response = client.post(MATCH, json={**SAMPLE, field: invalid})
    assert response.status_code == 422
    assert response.json()["detail"]
    assert "FastAPI" not in response.text


def test_success_and_validation_errors_keep_input_out_of_logs(client, caplog):
    marker = "synthetic-private-marker"
    payload = {**SAMPLE, "resume_text": f"Python {marker}"}
    with caplog.at_level(logging.DEBUG):
        valid = client.post(MATCH, json=payload)
        invalid = client.post(MATCH, json={**payload, "job_text": " "})
        malformed = client.post(
            MATCH,
            content=b'{"resume_text":"synthetic-private-marker",',
            headers={"Content-Type": "application/json"},
        )
    assert marker in valid.json()["evidence"]["resume"]["python"]
    assert valid.headers["cache-control"] == "no-store"
    assert marker not in caplog.text
    for response in (invalid, malformed):
        assert response.status_code == 422
        assert response.headers["cache-control"] == "no-store"
        assert set(response.json()) == {"detail"}
        assert marker not in response.text


def test_body_limit_precedes_json_decoding(client):
    oversized = b'{"resume_text":"synthetic-private-marker' + b"x" * (512 * 1024)
    response = client.post(
        MATCH, content=oversized, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 413
    assert response.json()["detail"]
    assert "synthetic-private-marker" not in response.text


def test_only_local_frontend_origins_pass_preflight(client):
    for origin in ("http://localhost:5173", "http://127.0.0.1:5173", "https://invalid.example"):
        response = client.options(
            MATCH, headers={"Origin": origin, "Access-Control-Request-Method": "POST"}
        )
        if origin == "https://invalid.example":
            assert "access-control-allow-origin" not in response.headers
        else:
            assert response.headers["access-control-allow-origin"] == origin


def test_catalog_filter_pages_and_validation(client):
    path = "/api/v1/projects"
    first = client.get(path, params={"page_size": 1}).json()
    second = client.get(path, params={"page_size": 1, "page": 2}).json()
    assert first["total"] == second["total"] == 42
    assert first["projects"][0]["id"] != second["projects"][0]["id"]
    result = client.get(path, params={"skill": "JS"}).json()
    assert result["total"] == 1 and "javascript" in result["projects"][0]["skills"]
    assert client.get(path, params={"page": 0}).status_code == 422
