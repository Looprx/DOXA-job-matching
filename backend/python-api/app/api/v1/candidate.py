"""Optional routes. The production of a match never saves text here."""

from typing import Annotated

from fastapi import APIRouter, Query
from sqlalchemy import text

from app.dependencies import DB, Employer, Student, User
from app.schemas.user import Decision, Identity, Profile, RecordId, Resume, Submission
from app.services import records

router = APIRouter()
Number = Annotated[int, Query(ge=1, le=1000)]
Size = Annotated[int, Query(ge=1, le=50)]


@router.get("/profiles/me", response_model=Identity)
def me(db: DB, user: User) -> dict:
    return records.profile(db, user)


@router.put("/profiles/me", response_model=Identity)
def edit_profile(db: DB, user: User, form: Profile) -> dict:
    return records.profile(db, user, form)


@router.delete("/profiles/me", status_code=204)
def erase_candidate(db: DB, user: Student) -> None:
    db.execute(
        text("DELETE FROM doxa.users WHERE id=:uid AND role='candidate'"), {"uid": user.id}
    )


@router.post("/resumes", status_code=201)
def save_resume(db: DB, user: Student, form: Resume) -> dict:
    """Opt in to saving a version. File extraction alone never calls this."""
    return records.add_resume(db, user.id, form.resume_text)


@router.get("/resumes")
def resumes(db: DB, user: Student, page: Number = 1, page_size: Size = 10) -> list[dict]:
    return records.page(
        db,
        """SELECT id,version,created_at FROM doxa.resumes
        WHERE candidate_id=:uid ORDER BY version DESC""",
        page,
        page_size,
        uid=user.id,
    )


@router.get("/resumes/{resume_id}")
def read_resume(db: DB, user: Student, resume_id: RecordId) -> dict:
    return records.one(
        db,
        """SELECT id,version,resume_text,created_at FROM doxa.resumes
        WHERE id=:id AND candidate_id=:uid""",
        id=resume_id,
        uid=user.id,
    )


@router.delete("/resumes/{resume_id}", status_code=204)
def remove_resume(db: DB, user: Student, resume_id: RecordId) -> None:
    records.one(
        db,
        "DELETE FROM doxa.resumes WHERE id=:id AND candidate_id=:uid RETURNING id",
        id=resume_id,
        uid=user.id,
    )


@router.put("/saved-jobs/{job_id}", status_code=204)
def bookmark(db: DB, user: Student, job_id: RecordId) -> None:
    records.published(db, job_id)
    db.execute(
        text(
            "INSERT INTO doxa.saved_jobs(candidate_id,job_id) VALUES(:uid,:job) ON CONFLICT DO NOTHING"
        ),
        {"uid": user.id, "job": job_id},
    )


@router.delete("/saved-jobs/{job_id}", status_code=204)
def unbookmark(db: DB, user: Student, job_id: RecordId) -> None:
    db.execute(
        text("DELETE FROM doxa.saved_jobs WHERE candidate_id=:uid AND job_id=:job"),
        {"uid": user.id, "job": job_id},
    )


@router.get("/saved-jobs")
def saved(db: DB, user: Student, page: Number = 1, page_size: Size = 10) -> list[dict]:
    return records.page(
        db,
        """SELECT j.id,j.title,s.saved_at FROM doxa.saved_jobs s
        JOIN doxa.jobs j ON s.job_id=j.id WHERE s.candidate_id=:uid AND j.status='published'
        ORDER BY s.saved_at DESC,j.id DESC""",
        page,
        page_size,
        uid=user.id,
    )


@router.post("/applications", status_code=201)
def apply(db: DB, user: Student, form: Submission) -> dict:
    """Record a synthetic lab submission only. No external message or delivery."""
    return records.submit(db, user.id, form)


@router.get("/applications")
def applications(db: DB, user: Student, page: Number = 1, page_size: Size = 10) -> list[dict]:
    return records.page(
        db,
        """SELECT a.id,a.job_id,a.applied_at,
        (SELECT status FROM doxa.application_events WHERE application_id=a.id ORDER BY step DESC LIMIT 1) AS status
        FROM doxa.applications a WHERE a.candidate_id=:uid ORDER BY a.id DESC""",
        page,
        page_size,
        uid=user.id,
    )


@router.get("/applications/{application_id}")
def detail(db: DB, user: User, application_id: RecordId) -> dict:
    return records.application(db, user, application_id)


@router.post("/applications/{application_id}/withdraw")
def withdraw(db: DB, user: Student, application_id: RecordId) -> dict:
    return records.transition(db, user, application_id, "withdrawn")


@router.get("/recruiter/applications")
def applicants(db: DB, user: Employer, page: Number = 1, page_size: Size = 10) -> list[dict]:
    return records.page(
        db,
        """SELECT a.id,a.job_id,a.applied_at FROM doxa.applications a
        JOIN doxa.jobs j ON j.id=a.job_id WHERE j.company_id=:company ORDER BY a.id DESC""",
        page,
        page_size,
        company=user.company_id,
    )


@router.post("/recruiter/applications/{application_id}/decision")
def decide(db: DB, user: Employer, application_id: RecordId, form: Decision) -> dict:
    """A recruiter explicitly chooses the next state. No match score is read."""
    return records.transition(db, user, application_id, form.status)
