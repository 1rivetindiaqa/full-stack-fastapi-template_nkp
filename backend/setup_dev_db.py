"""
Dev helper: create all SQLModel tables and seed the first superuser.
Runs from backend/ directory.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from sqlmodel import SQLModel, Session
from app.core.db import engine
from app.core.config import settings
from app import crud
from app.models import User, Item, UserCreate  # noqa: F401 — registers models


def main() -> None:
    print("Creating database tables via SQLModel...")
    SQLModel.metadata.create_all(engine)
    print("Tables created.")

    with Session(engine) as session:
        from sqlmodel import select
        user = session.exec(select(User).where(User.email == settings.FIRST_SUPERUSER)).first()
        if not user:
            print(f"Creating superuser: {settings.FIRST_SUPERUSER}")
            user_in = UserCreate(
                email=settings.FIRST_SUPERUSER,
                password=settings.FIRST_SUPERUSER_PASSWORD,
                is_superuser=True,
            )
            crud.create_user(session=session, user_create=user_in)
            print("Superuser created.")
        else:
            print(f"Superuser {settings.FIRST_SUPERUSER} already exists.")


if __name__ == "__main__":
    main()
