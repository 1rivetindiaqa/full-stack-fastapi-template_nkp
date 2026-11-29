"""
Dev helper: create all SQLModel tables and seed dev accounts.
Runs from backend/ directory.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from sqlmodel import SQLModel, Session, select
from app.core.db import engine
from app.core.config import settings
from app import crud
from app.models import User, Item, UserCreate  # noqa: F401 — registers models

SEED_ACCOUNTS = [
    UserCreate(email=settings.FIRST_SUPERUSER, password=settings.FIRST_SUPERUSER_PASSWORD, is_superuser=True,  full_name="Polaira Admin"),
    UserCreate(email="user@polaira.com",        password="polaira@789",                    is_superuser=False, full_name="Polaira User"),
]


def main() -> None:
    print("Creating database tables via SQLModel...")
    SQLModel.metadata.create_all(engine)
    print("Tables created.")

    with Session(engine) as session:
        for account in SEED_ACCOUNTS:
            existing = session.exec(select(User).where(User.email == account.email)).first()
            if existing:
                print(f"Already exists — skipping: {account.email}")
            else:
                crud.create_user(session=session, user_create=account)
                role = "superuser" if account.is_superuser else "user"
                print(f"Created {role}: {account.email}")


if __name__ == "__main__":
    main()
