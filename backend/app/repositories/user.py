from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.user import User


def get_user_by_email(db: Session, email: str) -> User | None:
    normalized_email = email.strip().lower()

    return db.scalar(
        select(User).where(
            func.lower(User.email) == normalized_email
        )
    )


def get_user_by_id(db: Session, user_id) -> User | None:
    return db.get(User, user_id)


def create_user(
    db: Session,
    name: str,
    email: str,
    password_hash: str,
) -> User:
    user = User(
        name=name.strip(),
        email=email.strip().lower(),
        password_hash=password_hash,
    )

    db.add(user)
    db.flush()

    return user