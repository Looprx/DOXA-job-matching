"""Provision one synthetic recruiter from a trusted terminal in the local lab."""

import getpass

from app.db.accounts import account_engine
from app.services.authentication import hasher
from sqlalchemy import text

EMAIL = "doxa-recruiter@example.org"


def main() -> None:
    with account_engine().begin() as db:
        if db.exec_driver_sql("SELECT current_database()").scalar_one() != "doxa_lab":
            raise SystemExit("Use the synthetic doxa_lab database only.")
        company = db.execute(text("SELECT name FROM doxa.companies WHERE id=1")).scalar()
        if company != "Demo Cedarbyte":
            raise SystemExit("Load the expected fixtures first.")
        exists = db.execute(
            text("SELECT id FROM doxa.users WHERE email=:email"), {"email": EMAIL}
        ).scalar()
        if exists is not None:
            raise SystemExit("This email already exists. No account changed.")
        password = getpass.getpass("New lab-only password (12 to 128 characters): ")
        if not 12 <= len(password) <= 128:
            raise SystemExit("Invalid password length.")
        uid = db.execute(
            text("""INSERT INTO doxa.users(email,role,company_id)
            VALUES(:email,'recruiter',1) RETURNING id"""),
            {"email": EMAIL},
        ).scalar_one()
        db.execute(
            text("INSERT INTO doxa.profiles(user_id,display_name) VALUES(:uid,'Lab reviewer')"),
            {"uid": uid},
        )
        db.execute(
            text("INSERT INTO doxa.credentials(user_id,password_hash) VALUES(:uid,:hashed)"),
            {"uid": uid, "hashed": hasher.hash(password)},
        )
    print(f"Local reviewer created for Demo Cedarbyte with email {EMAIL}")


if __name__ == "__main__":
    main()
