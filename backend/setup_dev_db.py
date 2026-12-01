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
from app.models import User, Item, UserCreate, ItemCreate  # noqa: F401 — registers models

SEED_ACCOUNTS = [
    UserCreate(email=settings.FIRST_SUPERUSER, password=settings.FIRST_SUPERUSER_PASSWORD, is_superuser=True,  full_name="Polaira Admin"),
    UserCreate(email="user@polaira.com",        password="polaira@789",                    is_superuser=False, full_name="Polaira User"),
    UserCreate(email="alice@polaira.com",        password="polaira@789",                    is_superuser=False, full_name="Alice Chen"),
    UserCreate(email="bob@polaira.com",          password="polaira@789",                    is_superuser=False, full_name="Bob Martinez"),
    UserCreate(email="charlie@polaira.com",      password="polaira@789",                    is_superuser=False, full_name="Charlie Kim"),
]

SEED_ITEMS: dict[str, list[ItemCreate]] = {
    "user@polaira.com": [
        ItemCreate(title="Onboarding checklist",        description="Steps to complete account setup and explore the dashboard"),
        ItemCreate(title="Q4 budget review",            description="Summary of department spending and forecast for next quarter"),
        ItemCreate(title="API integration notes",       description="Notes on connecting the internal reporting API to the data pipeline"),
        ItemCreate(title="Weekly standup template",     description="Reusable agenda template for Monday team syncs"),
        ItemCreate(title="Vendor comparison matrix",    description="Side-by-side evaluation of three shortlisted SaaS tools"),
    ],
    "alice@polaira.com": [
        ItemCreate(title="Design system audit",         description="Inventory of components that still use legacy tokens"),
        ItemCreate(title="User research synthesis",     description="Affinity map and key themes from last month's interviews"),
        ItemCreate(title="Figma handoff checklist",     description="Pre-handoff checks before engineering picks up a design"),
        ItemCreate(title="Accessibility backlog",       description="WCAG 2.1 AA gaps identified during the last review cycle"),
        ItemCreate(title="Competitive analysis",        description="UX teardown of three competing products released this year"),
        ItemCreate(title="Color token migration plan",  description="Phased rollout for replacing hardcoded hex values with --cl-* vars"),
    ],
    "bob@polaira.com": [
        ItemCreate(title="Infrastructure cost report",  description="Monthly AWS spend breakdown with anomaly annotations"),
        ItemCreate(title="DB index optimisation",       description="Slow-query log analysis and proposed composite indexes"),
        ItemCreate(title="CI pipeline refactor",        description="Plan to collapse the three parallel lint jobs into one"),
        ItemCreate(title="On-call runbook",             description="Escalation paths and remediation steps for the top five alerts"),
        ItemCreate(title="Kubernetes resource limits",  description="Recommended CPU/memory limits per service after load testing"),
        ItemCreate(title="Backup restore drill",        description="Checklist and results from the quarterly disaster-recovery test"),
        ItemCreate(title="Dependency upgrade log",      description="Tracking table for in-progress major-version library bumps"),
    ],
    "charlie@polaira.com": [
        ItemCreate(title="Sales pipeline review",       description="Deal stages and weighted pipeline value for the current quarter"),
        ItemCreate(title="Customer success playbook",   description="Touchpoint schedule and escalation triggers for new accounts"),
        ItemCreate(title="NPS survey analysis",         description="Score trends and verbatim themes from the last three surveys"),
        ItemCreate(title="Churn risk dashboard spec",   description="Requirements for the early-warning churn signal dashboard"),
        ItemCreate(title="Product feedback tracker",    description="Aggregated feature requests tagged by customer segment"),
        ItemCreate(title="Renewal forecast",            description="ARR at risk and renewal probability by account for Q1"),
        ItemCreate(title="Onboarding email sequence",   description="Draft cadence for the first 30 days post-signup"),
        ItemCreate(title="Partnership proposal",        description="Draft terms and integration scope for the pending channel deal"),
    ],
}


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

        for email, items in SEED_ITEMS.items():
            owner = session.exec(select(User).where(User.email == email)).first()
            if not owner:
                print(f"Owner not found, skipping items for: {email}")
                continue
            existing_titles = {
                row.title
                for row in session.exec(select(Item).where(Item.owner_id == owner.id))
            }
            for item_in in items:
                if item_in.title in existing_titles:
                    print(f"  Item already exists — skipping: '{item_in.title}'")
                else:
                    crud.create_item(session=session, item_in=item_in, owner_id=owner.id)
                    print(f"  Created item for {email}: '{item_in.title}'")


if __name__ == "__main__":
    main()
