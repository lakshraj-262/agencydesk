
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user_session import UserSession


def create_session(
    db: Session,
    user_id: UUID,
    refresh_token_hash: str,
    expires_at: datetime,
) -> UserSession:
    session = UserSession(
        user_id=user_id,
        refresh_token_hash=refresh_token_hash,
        expires_at=expires_at,
    )

    db.add(session)
    db.flush()

    return session


def get_session_by_refresh_hash(
    db: Session,
    refresh_token_hash: str,
) -> UserSession | None:
    return db.scalar(
        select(UserSession).where(
            UserSession.refresh_token_hash == refresh_token_hash
        )
    )


def get_session_by_id(
    db: Session,
    session_id: UUID,
) -> UserSession | None:
    return db.get(UserSession, session_id)


def revoke_session(
    db: Session,
    session: UserSession,
) -> None:
    if session.revoked_at is None:
        session.revoked_at = datetime.now(timezone.utc)

    db.flush()
