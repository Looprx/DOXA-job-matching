"""Opt-in PostgreSQL integration plus a private, in-memory SQL test double."""

import logging
import os

import pytest
from app.api.v1.jobs import router
from app.db import session
from app.services import jobs
from fastapi import FastAPI
from fastapi.testclient import TestClient

URL = "/api/v1/jobs"


@pytest.fixture
def client():
    # Exercise the optional router without changing the default app for other tests.
    app = FastAPI()
    app.include_router(router, prefix="/api/v1")
    with TestClient(app) as api:
        yield api


@pytest.fixture
def synthetic_jobs(monkeypatch):
    sql = pytest.importorskip("sqlalchemy", reason="Install the postgres extra for SQL tests")
    engine = sql.create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=sql.pool.StaticPool
    )
    with engine.begin() as conn:
        conn.exec_driver_sql("ATTACH DATABASE ':memory:' AS doxa")
        conn.exec_driver_sql("CREATE TABLE doxa.companies (id, name)")
        conn.exec_driver_sql("INSERT INTO doxa.companies VALUES (1,'Example Labs')")
        conn.exec_driver_sql(
            "CREATE TABLE doxa.jobs (id, company_id, title, description, location, "
            "work_mode, status, published_at, recruiter_id)"
        )
        conn.exec_driver_sql("""
            INSERT INTO doxa.jobs VALUES
            (1,1,'API Developer','Use SQL','Kochi','hybrid','published','2026-01-01T09:00Z',7),
            (2,1,'ML Engineer','Train','Pune','remote','published','2026-01-01T09:00Z',7),
            (3,1,'Tester','Private','Pune','remote','draft',NULL,7),
            (4,1,'Tester','Archived','Pune','remote','closed','2026-01-02T09:00Z',7),
            (5,1,'Intern','Learn','Pune','onsite','published','2025-12-01T09:00Z',7)
        """)
        conn.exec_driver_sql("CREATE TABLE doxa.job_requirements (job_id, skill_id, priority)")
        conn.exec_driver_sql("""
            INSERT INTO doxa.job_requirements VALUES
            (1,'sql','required'),(1,'python','required'),(1,'git','preferred'),
            (2,'machine learning','required'),(3,'sql','required')
        """)
        conn.exec_driver_sql("PRAGMA query_only = ON")
    monkeypatch.setattr(jobs, "read_only", engine.begin)
    yield
    engine.dispose()


def test_paginate_vacancies_before_joining_skills(client, synthetic_jobs):
    first = client.get(URL, params={"page_size": 1}).json()
    assert first["total"] == 3
    assert first["items"][0]["id"] == 2  # id breaks a publication time tie
    second = client.get(URL, params={"page_size": 1, "page": 2}).json()
    assert second["page"] == 2 and second["page_size"] == 1
    assert len(second["items"]) == 1
    job = second["items"][0]
    assert job == client.get(f"{URL}/1").json()
    assert job["required_skills"] == ["python", "sql"]
    assert job["preferred_skills"] == ["git"]
    assert "recruiter_id" not in job
    assert client.get(f"{URL}/5").json()["required_skills"] == []
    beyond = client.get(URL, params={"page": 4, "page_size": 1}).json()
    assert beyond["items"] == [] and beyond["total"] == 3


def test_combined_filters_and_literal_text(client, synthetic_jobs):
    query = {"role": " DeV ", "location": "KOCH", "skill": "Git", "work_mode": "hybrid"}
    result = client.get(URL, params=query).json()
    assert [row["id"] for row in result["items"]] == [1]
    assert result["items"][0]["required_skills"] == ["python", "sql"]
    assert client.get(URL, params={"skill": "ML"}).json()["items"][0]["id"] == 2
    assert client.get(URL, params={**query, "work_mode": "remote"}).json()["total"] == 0
    for literal in ("%", "_", "!", "O'Brien"):
        assert client.get(URL, params={"role": literal}).json()["total"] == 0


def test_hidden_and_absent_jobs_are_indistinguishable(client, synthetic_jobs):
    for job_id in (3, 4, 987):
        response = client.get(f"{URL}/{job_id}")
        assert response.status_code == 404
        assert response.json() == {"detail": "Job not found."}
    assert client.post(URL, json={"title": "Example"}).status_code == 405


@pytest.mark.parametrize(
    "query",
    [
        {"role": "  "},
        {"skill": "x" * 81},
        {"location": "A\x00B"},
        {"page": 0},
        {"page": 1001},
        {"page_size": 0},
        {"page_size": 51},
        {"work_mode": "other"},
        {"status": "draft"},
    ],
)
def test_invalid_filters_rejected_before_connecting(client, query):
    assert client.get(URL, params=query).status_code == 422


def test_invalid_id_rejected_before_connecting(client):
    for value in ["abc", "0", str(2**63)]:
        assert client.get(f"{URL}/{value}").status_code == 422


def test_configuration_error_never_exposes_url(client, monkeypatch, caplog):
    session._engine.cache_clear()
    marker = "synthetic-secret-marker"
    monkeypatch.setenv("DOXA_DATABASE_URL", f"invalid://reader:{marker}@localhost/lab")
    with caplog.at_level(logging.DEBUG):
        for path in [URL, URL + "/1"]:
            response = client.get(path)
            assert response.status_code == 503
            assert response.json() == {"detail": "Job listings are temporarily unavailable."}
    assert marker not in caplog.text


def test_driver_failure_is_safe(client, monkeypatch, caplog):
    sql = pytest.importorskip("sqlalchemy")
    marker = "synthetic-driver-message"

    def connection_failure():
        raise sql.exc.OperationalError("SELECT 1", {}, RuntimeError(marker))

    monkeypatch.setattr(session, "_engine", connection_failure)
    response = client.get(URL)
    assert response.status_code == 503
    assert marker not in response.text + caplog.text


@pytest.mark.skipif(
    not os.environ.get("DOXA_TEST_DATABASE_URL"),
    reason="Set DOXA_TEST_DATABASE_URL to the isolated, seeded PostgreSQL lab",
)
def test_postgres_seed_with_read_only_transactions(client, monkeypatch):
    """Read only the synthetic lab. No migrations, fixture writes or cleanup here."""
    monkeypatch.setenv("DOXA_DATABASE_URL", os.environ["DOXA_TEST_DATABASE_URL"])
    session._engine.cache_clear()
    try:
        with session.read_only() as conn:
            assert conn.exec_driver_sql("SHOW transaction_read_only").scalar_one() == "on"
            level = conn.exec_driver_sql("SHOW transaction_isolation").scalar_one()
            assert level == "repeatable read"
        published = client.get(URL, params={"skill": "Python"}).json()
        assert [j["id"] for j in published["items"]] == [102, 101]
        job = client.get(URL + "/101").json()
        assert job["company"] == "Demo Cedarbyte"
        assert job["required_skills"] == ["docker", "git", "python", "sql"]
        assert job["preferred_skills"] == ["fastapi"]
        assert client.get(URL + "/103").status_code == 404
        assert client.get(URL + "/104").status_code == 404
    finally:
        session._engine.cache_clear()
