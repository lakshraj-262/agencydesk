from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.workspace import ProjectMemberResponse
from app.services.workspace import list_project_members
from app.services.project_member import (
    assign_project_member,
    remove_project_member,
)

router = APIRouter(
    prefix="/projects",
    tags=["Project Members"],
)


@router.post(
    "/{agency_id}/{project_id}/members/{member_user_id}",
    status_code=status.HTTP_201_CREATED,
)
def assign_project_member_endpoint(
    agency_id: UUID,
    project_id: UUID,
    member_user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        assign_project_member(
            db=db,
            agency_id=agency_id,
            project_id=project_id,
            member_user_id=member_user_id,
            current_user_id=current_user.id,
        )

        return {"detail": "Member assigned to project successfully"}

    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.delete(
    "/{agency_id}/{project_id}/members/{member_user_id}",
    status_code=status.HTTP_200_OK,
)
def remove_project_member_endpoint(
    agency_id: UUID,
    project_id: UUID,
    member_user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        remove_project_member(
            db=db,
            agency_id=agency_id,
            project_id=project_id,
            member_user_id=member_user_id,
            current_user_id=current_user.id,
        )

        return {
            "detail": "Member removed from project successfully. "
            "Their assigned tasks have been unassigned."
        }

    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))

    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

@router.get(
    "/{agency_id}/{project_id}/members",
    response_model=list[ProjectMemberResponse],
)
def list_project_members_endpoint(
    agency_id: UUID,
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        result = list_project_members(
            db, agency_id, project_id, current_user.id
        )
        if result is None:
            raise HTTPException(status_code=404, detail="Project not found")
        return result
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
