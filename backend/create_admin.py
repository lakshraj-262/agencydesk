from getpass import getpass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.database.connection import engine
from app.models.user import User
from app.models.agency import Agency
from app.models.agency_membership import AgencyMembership


name = input("Admin name: ").strip()
email = input("Admin email: ").strip().lower()
agency_name = input("Agency name: ").strip()
password = getpass("Admin password: ")

if not name or not email or not agency_name:
    raise ValueError("Name, email, and agency name are required")

if len(password) < 12:
    raise ValueError("Password must contain at least 12 characters")

with Session(engine) as db:
    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise ValueError("A user with this email already exists")

    try:
        user = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
        )
        agency = Agency(name=agency_name)

        db.add_all([user, agency])
        db.flush()

        membership = AgencyMembership(
            agency_id=agency.id,
            user_id=user.id,
            role="agency_admin",
        )

        db.add(membership)
        db.commit()

        print("Admin account and agency created successfully.")
        print(f"Admin email: {user.email}")
        print(f"Agency ID: {agency.id}")

    except Exception:
        db.rollback()
        raise