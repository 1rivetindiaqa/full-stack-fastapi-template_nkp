"""
One-shot script: create polaira.com dummy accounts.
Run from the backend/ directory:  python seed_polaira_accounts.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from sqlmodel import Session, select
from app.core.db import engine
from app.models import User, UserCreate
from app import crud

ACCOUNTS = [
    UserCreate(email="admin@polaira.com", password="polaira@789", is_superuser=True,  full_name="Polaira Admin"),
    UserCreate(email="user@polaira.com",  password="polaira@789", is_superuser=False, full_name="Polaira User"),
]

with Session(engine) as session:
    for account in ACCOUNTS:
        existing = session.exec(select(User).where(User.email == account.email)).first()
        if existing:
            print(f"Already exists — skipping: {account.email}")
        else:
            crud.create_user(session=session, user_create=account)
            role = "superuser" if account.is_superuser else "user"
            print(f"Created {role}: {account.email}")
