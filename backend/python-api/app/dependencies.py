"""Shared authentication and role checks for the optional product API."""

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import Connection, text

from app.db.accounts import transaction
from app.services.authentication import digest

DB = Annotated[Connection, Depends(transaction, scope="function")]
Bearer = Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))]


@dataclass(frozen=True)
class Actor:
    id: int
    role: str
    company_id: int | None
    session: str


def current(db: DB, bearer: Bearer) -> Actor:
    if bearer:
        key = digest(bearer.credentials)
        row = db.execute(
            text("""SELECT u.id,u.role,u.company_id FROM doxa.sessions s
            JOIN doxa.users u ON s.user_id=u.id WHERE token_digest=:k AND expires_at>now()"""),
            {"k": key},
        ).first()
        if row:
            return Actor(row.id, row.role, row.company_id, key)
    raise HTTPException(401, "Sign in again.", headers={"WWW-Authenticate": "Bearer"})


User = Annotated[Actor, Depends(current)]


def candidate(user: User) -> Actor:
    if user.role != "candidate":
        raise HTTPException(403, "Candidate access required.")
    return user


def recruiter(user: User) -> Actor:
    if user.role != "recruiter" or not user.company_id:
        raise HTTPException(403, "Recruiter access required.")
    return user


Student = Annotated[Actor, Depends(candidate)]
Employer = Annotated[Actor, Depends(recruiter)]
