
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.auth import UserResponse
from app.schemas.invitation import (
    ExistingInvitationAccept,
    InvitationAccept,
    InvitationCreate,
    InvitationResponse,
)
from app.schemas.workspace import AdminInvitationResponse
from app.services.workspace import list_agency_invitations
from app.services.invitation import (
    accept_invitation,
    accept_invitation_for_existing_user,
    create_agency_invitation,
    revoke_agency_invitation,
)

router = APIRouter(prefix="/invitations", tags=["Invitations"])


@router.post("/accept", response_model=UserResponse)
def accept_invitation_endpoint(
    data: InvitationAccept,
    db: Session = Depends(get_db),
):
    try:
        return accept_invitation(
            db=db,
            token=data.token,
            name=data.name,
            password=data.password,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/accept-existing", response_model=UserResponse)
def accept_existing_invitation_endpoint(
    data: ExistingInvitationAccept,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return accept_invitation_for_existing_user(
            db=db,
            token=data.token,
            user=current_user,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/{agency_id}/create")
def create_invitation_endpoint(
    agency_id: UUID,
    data: InvitationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        invitation, token = create_agency_invitation(
            db=db,
            agency_id=agency_id,
            invited_by=current_user.id,
            email=data.email,
            role=data.role,
            client_id=data.client_id,
        )

        return {
            "invitation": InvitationResponse.model_validate(invitation),
            "token": token,
        }

    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.post("/{agency_id}/{invitation_id}/revoke", response_model=InvitationResponse)
def revoke_invitation_endpoint(
    agency_id: UUID,
    invitation_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return revoke_agency_invitation(
            db=db,
            agency_id=agency_id,
            invitation_id=invitation_id,
            current_user_id=current_user.id,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.get("/{agency_id}", response_model=list[AdminInvitationResponse])
def list_invitations_endpoint(
    agency_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return list_agency_invitations(db, agency_id, current_user.id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
