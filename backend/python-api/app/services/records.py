"""Private lab records. Scope every lookup by the authenticated actor."""

from fastapi import HTTPException
from sqlalchemy import Connection, text

from app.dependencies import Actor
from app.schemas.user import Profile, Submission


def one(db: Connection, query: str, **params) -> dict:
    row = db.execute(text(query), params).mappings().first()
    if row is None:
        raise HTTPException(404, "Record not found.")
    return dict(row)


def page(db: Connection, query: str, number: int, size: int, **params) -> list[dict]:
    rows = db.execute(
        text(query + " LIMIT :limit OFFSET :offset"),
        {**params, "limit": size, "offset": (number - 1) * size},
    )
    return [dict(row) for row in rows.mappings()]


def profile(db: Connection, user: Actor, edit: Profile | None = None) -> dict:
    if edit is not None:
        db.execute(
            text(
                "UPDATE doxa.profiles SET display_name=:display_name, location=:location WHERE user_id=:id"
            ),
            {"id": user.id, **edit.model_dump()},
        )
    return one(
        db,
        """SELECT u.id,u.email,u.role,p.display_name,p.location
        FROM doxa.users u JOIN doxa.profiles p ON u.id=p.user_id WHERE u.id=:uid""",
        uid=user.id,
    )


def add_resume(db: Connection, uid: int, content: str) -> dict:
    # Serialize allocations for this candidate, including concurrent uploads.
    db.execute(text("SELECT pg_advisory_xact_lock(:uid)"), {"uid": uid})
    return one(
        db,
        """INSERT INTO doxa.resumes(candidate_id,version,resume_text)
        SELECT :uid,coalesce(max(version),0)+1,:content FROM doxa.resumes WHERE candidate_id=:uid
        RETURNING id,version,created_at""",
        uid=uid,
        content=content,
    )


def published(db: Connection, job_id: int) -> None:
    one(db, "SELECT id FROM doxa.jobs WHERE id=:id AND status='published'", id=job_id)


def submit(db: Connection, uid: int, form: Submission) -> dict:
    published(db, form.job_id)
    if form.share_resume is not True:
        raise HTTPException(422, "Confirm sharing the selected version.")
    return one(
        db,
        """INSERT INTO doxa.applications(candidate_id,job_id,resume_id)
        SELECT :uid,:job,id FROM doxa.resumes WHERE candidate_id=:uid AND id=:resume
        RETURNING id,job_id,resume_id,applied_at""",
        uid=uid,
        job=form.job_id,
        resume=form.resume_id,
    )


def application(db: Connection, actor: Actor, app_id: int) -> dict:
    # The only shared document is the exact version attached to this submission.
    item = one(
        db,
        """SELECT a.id,a.job_id,j.title,a.applied_at,a.resume_id,r.resume_text
        FROM doxa.applications a JOIN doxa.jobs j ON j.id=a.job_id
        JOIN doxa.resumes r ON a.resume_id=r.id WHERE a.id=:id AND
        ((:role='candidate' AND a.candidate_id=:uid) OR
         (:role='recruiter' AND j.company_id=:company))""",
        id=app_id,
        role=actor.role,
        uid=actor.id,
        company=actor.company_id,
    )
    item["events"] = [
        dict(e)
        for e in db.execute(
            text("""SELECT status,occurred_at FROM doxa.application_events
        WHERE application_id=:id ORDER BY step"""),
            {"id": app_id},
        ).mappings()
    ]
    return item


def transition(db: Connection, user: Actor, app_id: int, status: str) -> dict:
    application(db, user, app_id)
    # validate_event serializes decisions and rejects invalid actors/transitions.
    return one(
        db,
        """INSERT INTO doxa.application_events(application_id,status,actor_id)
        VALUES(:id,:status,:actor) RETURNING status,occurred_at""",
        id=app_id,
        status=status,
        actor=user.id,
    )
