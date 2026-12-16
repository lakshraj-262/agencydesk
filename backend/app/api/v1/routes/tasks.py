from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.task import (
    TaskCreate,
    TaskResponse,
    TaskUpdate,
)
from app.services.task import (
    create_project_task,
    list_project_tasks,
    update_project_task,
)

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post(
    "/{agency_id}/{project_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_task_endpoint(
    agency_id: UUID,
    project_id: UUID,
    data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_project_task(
            db=db,
            agency_id=agency_id,
            project_id=project_id,
            current_user_id=current_user.id,
            data=data,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get(
    "/{agency_id}/{project_id}",
    response_model=list[TaskResponse],
)
def list_tasks_endpoint(
    agency_id: UUID,
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return list_project_tasks(
            db=db,
            agency_id=agency_id,
            project_id=project_id,
            current_user_id=current_user.id,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.patch(
    "/{agency_id}/{project_id}/{task_id}",
    response_model=TaskResponse,
)
def update_task_endpoint(
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return update_project_task(
            db=db,
            agency_id=agency_id,
            project_id=project_id,
            task_id=task_id,
            current_user_id=current_user.id,
            changes=data.model_dump(exclude_unset=True),
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        message = str(exc)
        error_status = (
            404 if message == "Task not found in this project"
            else 400
        )
        raise HTTPException(status_code=error_status, detail=message)