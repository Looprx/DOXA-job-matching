"""Synthetic account journeys. Run inside a rollback-only PostgreSQL transaction."""

import os
import secrets

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

pytestmark = pytest.mark.skipif(
    not os.getenv("DOXA_TEST_ACCOUNTS_URL"),
    reason="Requires the isolated doxa_lab and doxa_api",
)
BASE = "/api/v1"


@pytest.fixture
def lab(monkeypatch):
    from app.api.v1 import auth, candidate
    from app.db.accounts import account_engine, transaction
    from app.services.authentication import _attempts
    from sqlalchemy import text
    from sqlalchemy.exc import IntegrityError

    _attempts.clear()
    monkeypatch.setenv("DOXA_ACCOUNTS_URL", os.environ["DOXA_TEST_ACCOUNTS_URL"])
    account_engine.cache_clear()
    app = FastAPI()
    app.include_router(auth.router, prefix=BASE)
    app.include_router(candidate.router, prefix=BASE)
    with account_engine().connect() as connection:
        outer = connection.begin()
        assert (
            connection.exec_driver_sql("SELECT current_database()").scalar_one() == "doxa_lab"
        )
        assert connection.exec_driver_sql("SELECT current_user").scalar_one() == "doxa_api"

        def nested():
            try:
                with connection.begin_nested():
                    yield connection
            except IntegrityError:
                raise HTTPException(409, "Conflict") from None

        app.dependency_overrides[transaction] = nested
        try:
            with TestClient(app) as client:
                yield client, connection, text
        finally:
            outer.rollback()
            account_engine.cache_clear()
            _attempts.clear()


def account(client, name):
    body = {"email": name + "@example.org", "password": secrets.token_urlsafe(22)}
    data = {**body, "display_name": "Demo " + name}
    result = client.post(BASE + "/auth/register", json=data)
    assert result.status_code == 201, result.text
    assert result.json()["role"] == "candidate"
    login = client.post(BASE + "/auth/login", json=body)
    assert login.status_code == 200, login.text
    return {"Authorization": "Bearer " + login.json()["access_token"]}, data


def test_registration_expiration_logout_and_deletion(lab):
    client, db, sql = lab
    path = BASE + "/profiles/me"
    assert client.get(path).status_code == 401
    headers, data = account(client, "demo-first")
    assert client.post(BASE + "/auth/register", json=data).status_code == 409
    assert (
        client.post(BASE + "/auth/register", json={**data, "role": "recruiter"}).status_code
        == 422
    )
    body = {"email": data["email"], "password": data["password"]}
    assert (
        client.post(
            BASE + "/auth/login", json={**body, "password": "deliberately-wrong"}
        ).status_code
        == 401
    )
    result = client.put(
        path, headers=headers, json={"display_name": "Demo", "location": "Kochi"}
    )
    assert result.json()["location"] == "Kochi"
    uid = result.json()["id"]
    row = db.execute(
        sql("""SELECT password_hash,token_digest FROM doxa.credentials
        JOIN doxa.sessions USING(user_id) WHERE user_id=:id"""),
        {"id": uid},
    ).one()
    assert (
        row.password_hash.startswith("$argon2id$") and data["password"] not in row.password_hash
    )
    assert row.token_digest not in headers["Authorization"]
    assert client.post(BASE + "/auth/logout", headers=headers).status_code == 204
    assert client.get(path, headers=headers).status_code == 401
    token = client.post(BASE + "/auth/login", json=body).json()["access_token"]
    # Expiry can be simulated by replacing this lab-only session.
    db.execute(sql("DELETE FROM doxa.sessions WHERE user_id=:id"), {"id": uid})
    from app.services.authentication import digest

    db.execute(
        sql("INSERT INTO doxa.sessions VALUES(:digest,:id,now()-interval '1 hour')"),
        {"id": uid, "digest": digest(token)},
    )
    assert client.get(path, headers={"Authorization": "Bearer " + token}).status_code == 401
    token = client.post(BASE + "/auth/login", json=body).json()["access_token"]
    h = {"Authorization": "Bearer " + token}
    assert client.delete(path, headers=h).status_code == 204
    assert client.get(path, headers=h).status_code == 401
    assert client.post(BASE + "/auth/login", json=body).status_code == 401


def test_ownership_sharing_human_decisions_and_cascade(lab):
    from app.services.authentication import digest

    client, db, sql = lab
    a, _ = account(client, "demo-owner")
    b, _ = account(client, "demo-other")
    cv = BASE + "/resumes"
    jobs = BASE + "/saved-jobs"
    apps = BASE + "/applications"
    uid = client.get(BASE + "/profiles/me", headers=a).json()["id"]
    for version in [1, 2]:
        created = client.post(cv, headers=a, json={"resume_text": f"SQL demo {version}"})
        assert created.status_code == 201, created.text
        assert created.json()["version"] == version
    first, second = client.get(cv, headers=a).json()
    assert first["version"] == 2
    assert "resume_text" not in first
    shared = second["id"]
    for method in [client.delete, client.get]:
        assert method(f"{cv}/{shared}", headers=b).status_code == 404
    assert client.get(cv, headers=b).json() == []
    for _ in range(2):
        assert client.put(jobs + "/101", headers=a).status_code == 204
    assert len(client.get(jobs, headers=a).json()) == 1
    assert client.get(jobs, headers=b).json() == []
    assert client.put(jobs + "/103", headers=a).status_code == 404
    form = {"job_id": 101, "resume_id": shared, "share_resume": True}
    assert client.post(apps, headers=a, json={**form, "share_resume": False}).status_code == 422
    assert client.post(apps, headers=b, json=form).status_code == 404
    response = client.post(apps, headers=a, json=form)
    assert response.status_code == 201, response.text
    key = response.json()["id"]
    path = f"{apps}/{key}"
    assert client.post(apps, headers=a, json=form).status_code == 409
    assert client.delete(f"{cv}/{shared}", headers=a).status_code == 409
    assert client.get(path, headers=b).status_code == 404
    assert client.post(path + "/withdraw", headers=b).status_code == 404
    decision = f"{BASE}/recruiter/applications/{key}/decision"
    assert client.post(decision, headers=a, json={"status": "shortlisted"}).status_code == 403

    def recruiter(id):
        token = secrets.token_urlsafe(32)
        db.execute(sql("INSERT INTO doxa.credentials VALUES(:uid,'disabled')"), {"uid": id})
        db.execute(
            sql("INSERT INTO doxa.sessions VALUES(:digest,:uid,now()+interval '1 hour')"),
            {"uid": id, "digest": digest(token)},
        )
        return {"Authorization": "Bearer " + token}

    employer = recruiter(3)
    other = recruiter(4)
    assert client.get(cv, headers=employer).status_code == 403
    assert client.get(path, headers=other).status_code == 404
    assert (
        client.post(decision, headers=other, json={"status": "shortlisted"}).status_code == 404
    )
    assert client.get(path, headers=employer).json()["resume_text"] == "SQL demo 1"
    assert (
        client.post(decision, headers=employer, json={"status": "offered"}).status_code == 409
    )
    assert (
        client.post(decision, headers=employer, json={"status": "shortlisted"}).status_code
        == 200
    )
    assert client.post(path + "/withdraw", headers=a).status_code == 200
    assert [row["status"] for row in client.get(path, headers=a).json()["events"]] == [
        "applied",
        "shortlisted",
        "withdrawn",
    ]
    assert client.delete(BASE + "/profiles/me", headers=a).status_code == 204
    assert client.get(path, headers=employer).status_code == 404
    assert (
        db.execute(
            sql("SELECT count(*) FROM doxa.resumes WHERE candidate_id=:id"), {"id": uid}
        ).scalar_one()
        == 0
    )


def test_rate_limit(lab):
    from app.services.authentication import _attempts, limit_auth

    for _ in range(20):
        limit_auth()
    with pytest.raises(HTTPException) as error:
        limit_auth()
    assert error.value.status_code == 429
    assert len(_attempts) == 20
