from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectResponse
from app.services.project import (
    create_agency_project,
    list_agency_projects,
)

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post(
    "/{agency_id}",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_project_endpoint(
    agency_id: UUID,
    data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_agency_project(
            db=db,
            agency_id=agency_id,
            current_user_id=current_user.id,
            client_id=data.client_id,
            name=data.name,
            description=data.description,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get(
    "/{agency_id}",
    response_model=list[ProjectResponse],
)
def list_projects_endpoint(
    agency_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_agency_projects(
        db=db,
        agency_id=agency_id,
        current_user_id=current_user.id,
    )