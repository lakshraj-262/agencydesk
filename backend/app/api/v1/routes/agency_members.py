from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.workspace import AgencyMemberResponse
from app.services.workspace import list_agency_members

router = APIRouter(prefix="/agencies", tags=["Agency Members"])


@router.get("/{agency_id}/members", response_model=list[AgencyMemberResponse])
def list_agency_members_endpoint(
    agency_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return list_agency_members(db, agency_id, current_user.id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
