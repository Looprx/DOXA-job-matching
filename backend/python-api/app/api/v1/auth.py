from fastapi import APIRouter
from sqlalchemy import text

from app.dependencies import DB, User
from app.schemas.user import Login, Registration, Session
from app.services import authentication

router = APIRouter(prefix="/auth")


@router.post("/register", status_code=201)
def register(form: Registration, db: DB) -> dict:
    return authentication.register(db, form)


@router.post("/login")
def login(form: Login, db: DB) -> Session:
    return authentication.login(db, form)


@router.post("/logout", status_code=204)
def logout(db: DB, user: User) -> None:
    db.execute(text("DELETE FROM doxa.sessions WHERE token_digest=:key"), {"key": user.session})
