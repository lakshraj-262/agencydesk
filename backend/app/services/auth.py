
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    verify_password,
    generate_refresh_token,
    hash_refresh_token,
    create_access_token,
)
from app.models.user import User
from app.models.user_session import UserSession
from app.repositories.user import get_user_by_email
from app.repositories.user_session import (
    create_session,
    get_session_by_refresh_hash,
    get_session_by_id,
)


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:
    user = get_user_by_email(db, email)

    if user is None:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user


def create_login_session(
    db: Session,
    user: User,
) -> tuple[str, str]:
    refresh_token = generate_refresh_token()

    expires_at = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )

    session = create_session(
        db=db,
        user_id=user.id,
        refresh_token_hash=hash_refresh_token(refresh_token),
        expires_at=expires_at,
    )

    access_token = create_access_token(
        str(user.id),
        str(session.id),
    )

    db.commit()

    return access_token, refresh_token


def rotate_refresh_token(
    db: Session,
    refresh_token: str,
) -> tuple[str, str] | None:
    token_hash = hash_refresh_token(refresh_token)

    session = db.query(UserSession).filter(
        UserSession.refresh_token_hash == token_hash
    ).with_for_update().first()

    if session is None:
        return None

    now = datetime.now(timezone.utc)

    if session.revoked_at is not None or session.expires_at <= now:
        return None

    user = db.get(User, session.user_id)

    if user is None:
        return None

    new_refresh_token = generate_refresh_token()

    session.refresh_token_hash = hash_refresh_token(new_refresh_token)
    session.last_used_at = now

    access_token = create_access_token(
        str(user.id),
        str(session.id),
    )

    db.commit()

    return access_token, new_refresh_token


def logout_session(
    db: Session,
    refresh_token: str,
) -> None:
    token_hash = hash_refresh_token(refresh_token)

    session = get_session_by_refresh_hash(db, token_hash)

    if session is not None and session.revoked_at is None:
        session.revoked_at = datetime.now(timezone.utc)

    db.commit()


def is_session_active(
    db: Session,
    session_id: UUID,
) -> bool:
    session = get_session_by_id(db, session_id)

    if session is None:
        return False

    now = datetime.now(timezone.utc)

    return (
        session.revoked_at is None
        and session.expires_at > now
    )
