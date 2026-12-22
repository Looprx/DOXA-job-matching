"""Single-process local authentication. The database stores no usable bearer token."""

import hashlib
import secrets
import threading
import time
from collections import deque

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import HTTPException
from sqlalchemy import Connection, text

from app.schemas.user import Login, Registration, Session

hasher = PasswordHasher(memory_cost=19456, time_cost=2, parallelism=1)
_dummy = hasher.hash(secrets.token_urlsafe(32))
_attempts: deque[float] = deque()
_lock = threading.Lock()


def limit_auth() -> None:
    """One local server, at most 20 expensive password operations per minute."""
    with _lock:
        now = time.monotonic()
        while _attempts and _attempts[0] <= now - 60:
            _attempts.popleft()
        if len(_attempts) >= 20:
            raise HTTPException(
                429, "Too many attempts. Wait a minute.", headers={"Retry-After": "60"}
            )
        _attempts.append(now)


def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def register(db: Connection, form: Registration) -> dict:
    limit_auth()
    hashed = hasher.hash(form.password.get_secret_value())
    uid = db.execute(
        text("INSERT INTO doxa.users(email,role) VALUES (:email,'candidate') RETURNING id"),
        {"email": form.email.lower()},
    ).scalar_one()
    db.execute(
        text("INSERT INTO doxa.profiles(user_id,display_name) VALUES(:id,:name)"),
        {"id": uid, "name": form.display_name},
    )
    db.execute(
        text("INSERT INTO doxa.credentials(user_id,password_hash) VALUES(:id,:hash)"),
        {"id": uid, "hash": hashed},
    )
    return {"id": uid, "role": "candidate"}


def login(db: Connection, form: Login) -> Session:
    limit_auth()
    row = db.execute(
        text("""SELECT u.id,c.password_hash FROM doxa.users u
        JOIN doxa.credentials c ON c.user_id=u.id WHERE u.email=:email"""),
        {"email": form.email.lower()},
    ).first()
    try:
        valid: bool = hasher.verify(
            row.password_hash if row else _dummy, form.password.get_secret_value()
        )
    except VerificationError:
        valid = False
    if not row or not valid:
        raise HTTPException(401, "Invalid email or password.")
    token = secrets.token_urlsafe(32)
    db.execute(text("DELETE FROM doxa.sessions WHERE expires_at<=now()"))
    db.execute(
        text("""INSERT INTO doxa.sessions(token_digest,user_id,expires_at)
        VALUES(:digest,:uid,now()+interval '1 hour')"""),
        {"uid": row.id, "digest": digest(token)},
    )
    return Session(access_token=token)
