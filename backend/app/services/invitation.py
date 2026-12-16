from datetime import datetime, timedelta, timezone

from app.core.security import hash_password
from app.repositories.user import create_user, get_user_by_email
from app.repositories.agency_membership import create_agency_membership
from app.repositories.client_contact import create_client_contact
from app.repositories.invitation import (
    get_invitation_by_token_hash,
    mark_invitation_accepted,
)
from sqlalchemy import select
from app.models.client_contact import ClientContact
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    generate_invitation_token,
    hash_invitation_token,
)
from app.repositories.agency_membership import get_agency_membership
from app.repositories.client import get_client_by_id
from app.repositories.invitation import (
    create_invitation,
    get_pending_invitation,
    revoke_invitation,
    Invitation,
)

ALLOWED_ROLES = {"agency_admin", "agency_member", "client_user"}


def create_agency_invitation(
    db: Session,
    agency_id,
    invited_by,
    email: str,
    role: str,
    client_id=None,
):
    email = email.strip().lower()

    if role not in ALLOWED_ROLES:
        raise ValueError("Invalid invitation role")

    membership = get_agency_membership(db, agency_id, invited_by)

    if membership is None or membership.role != "agency_admin":
        raise PermissionError("Only agency administrators can invite users")

    if role == "client_user":
        if client_id is None:
            raise ValueError("Client ID is required for client invitations")

        if get_client_by_id(db, client_id, agency_id) is None:
            raise ValueError("Client does not belong to this agency")
    elif client_id is not None:
        raise ValueError("Staff invitations cannot include a client ID")

    existing = get_pending_invitation(
        db, agency_id, email, role, client_id
    )

    if existing is not None:
        raise ValueError("A pending invitation already exists")

    token = generate_invitation_token()

    try:
        invitation = create_invitation(
            db=db,
            agency_id=agency_id,
            email=email,
            role=role,
            client_id=client_id,
            token_hash=hash_invitation_token(token),
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
            invited_by=invited_by,
        )

        db.commit()
        db.refresh(invitation)

    except IntegrityError:
        db.rollback()
        raise ValueError("A conflicting invitation already exists")

    return invitation, token

def accept_invitation(db: Session, token: str, name: str, password: str):
    token_hash = hash_invitation_token(token)

    invitation = get_invitation_by_token_hash(db, token_hash)

    if invitation is None:
        raise ValueError("Invalid invitation token")

    if invitation.status != "pending":
        raise ValueError("Invitation is no longer pending")

    now = datetime.now(timezone.utc)

    if invitation.expires_at <= now:
        invitation.status = "expired"
        db.commit()
        raise ValueError("Invitation has expired")

    existing_user = get_user_by_email(db, invitation.email)

    if existing_user is not None:
        raise ValueError(
            "An account with this email already exists. Sign in to accept this invitation."
        )

    try:
        with db.begin_nested():
            user = create_user(
                db,
                name=name,
                email=invitation.email,
                password_hash=hash_password(password),
            )

            if invitation.role == "client_user":
                create_client_contact(
                    db,
                    agency_id=invitation.agency_id,
                    client_id=invitation.client_id,
                    user_id=user.id,
                )
            else:
                create_agency_membership(
                    db,
                    agency_id=invitation.agency_id,
                    user_id=user.id,
                    role=invitation.role,
                )

            mark_invitation_accepted(db, invitation)

        db.commit()
        return user

    except Exception:
        db.rollback()
        raise

def accept_invitation_for_existing_user(db: Session, token: str, user):
    token_hash = hash_invitation_token(token)
    invitation = get_invitation_by_token_hash(db, token_hash)

    if invitation is None:
        raise ValueError("Invalid invitation token")

    if invitation.status != "pending":
        raise ValueError("Invitation is no longer pending")

    now = datetime.now(timezone.utc)

    if invitation.expires_at <= now:
        invitation.status = "expired"
        db.commit()
        raise ValueError("Invitation has expired")

    if user.email.strip().lower() != invitation.email.strip().lower():
        raise PermissionError("This invitation belongs to another email address")

    try:
        if invitation.role == "client_user":
            existing_contact = db.scalar(
                select(ClientContact).where(
                    ClientContact.client_id == invitation.client_id,
                    ClientContact.user_id == user.id,
                )
            )

            if existing_contact:
                raise ValueError("You are already a contact for this client")

            create_client_contact(
                db,
                invitation.agency_id,
                invitation.client_id,
                user.id,
            )
        else:
            if get_agency_membership(db, invitation.agency_id, user.id):
                raise ValueError("You are already a member of this agency")

            create_agency_membership(
                db,
                invitation.agency_id,
                user.id,
                invitation.role,
            )

        mark_invitation_accepted(db, invitation)
        db.commit()
        return user

    except Exception:
        db.rollback()
        raise

def revoke_agency_invitation(
    db: Session,
    agency_id,
    invitation_id,
    current_user_id,
):
    membership = get_agency_membership(
        db, agency_id, current_user_id
    )

    if membership is None or membership.role != "agency_admin":
        raise PermissionError("Only agency administrators can revoke invitations")

    invitation = db.scalar(
        select(Invitation).where(
            Invitation.id == invitation_id,
            Invitation.agency_id == agency_id,
        )
    )

    if invitation is None:
        raise ValueError("Invitation not found")

    if invitation.status != "pending":
        raise ValueError("Only pending invitations can be revoked")

    revoke_invitation(db, invitation)
    db.commit()
    db.refresh(invitation)

    return invitation