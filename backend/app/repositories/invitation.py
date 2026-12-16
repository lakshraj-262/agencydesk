from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.invitation import Invitation


def get_invitation_by_token_hash(
    db: Session,
    token_hash: str,
) -> Invitation | None:
    return db.scalar(
        select(Invitation)
        .where(Invitation.token_hash == token_hash)
        .with_for_update()
    )

def get_pending_invitation(
    db: Session,
    agency_id,
    email: str,
    role: str,
    client_id=None,
) -> Invitation | None:
    query = select(Invitation).where(
        Invitation.agency_id == agency_id,
        Invitation.email == email.strip().lower(),
        Invitation.role == role,
        Invitation.status == "pending",
    )

    if client_id is None:
        query = query.where(Invitation.client_id.is_(None))
    else:
        query = query.where(Invitation.client_id == client_id)

    return db.scalar(query)

def create_invitation(
    db: Session,
    agency_id,
    email: str,
    role: str,
    client_id,
    token_hash: str,
    expires_at,
    invited_by,
) -> Invitation:
    invitation = Invitation(
        agency_id=agency_id,
        email=email.strip().lower(),
        role=role,
        client_id=client_id,
        token_hash=token_hash,
        status="pending",
        expires_at=expires_at,
        invited_by=invited_by,
    )

    db.add(invitation)
    db.flush()

    return invitation

def mark_invitation_accepted(db: Session, invitation: Invitation) -> None:
    from datetime import datetime, timezone

    invitation.status = "accepted"
    invitation.accepted_at = datetime.now(timezone.utc)
    db.flush()

def revoke_invitation(db: Session, invitation: Invitation) -> Invitation:
    invitation.status = "revoked"
    db.flush()
    return invitation