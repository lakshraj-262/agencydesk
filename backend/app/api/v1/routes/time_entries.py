from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.time_entry import (
    ProjectTimeSummary,
    TimeEntryCreate,
    TimeEntryResponse,
)
from app.services.time_entry import (
    create_task_time_entry,
    get_project_time_summary,
    list_project_time_entries,
)

router = APIRouter(
    prefix="/time-entries",
    tags=["Time Tracking"],
)


@router.post(
    "/{agency_id}/{project_id}/{task_id}",
    response_model=TimeEntryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_time_entry_endpoint(
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    payload: TimeEntryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_task_time_entry(
        db=db,
        agency_id=agency_id,
        project_id=project_id,
        task_id=task_id,
        user_id=current_user.id,
        duration_minutes=payload.duration_minutes,
        note=payload.note,
        entry_date=payload.entry_date,
    )


@router.get(
    "/{agency_id}/{project_id}",
    response_model=list[TimeEntryResponse],
)
def list_time_entries_endpoint(
    agency_id: UUID,
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_project_time_entries(
        db=db,
        agency_id=agency_id,
        project_id=project_id,
        user_id=current_user.id,
    )


@router.get(
    "/{agency_id}/{project_id}/summary",
    response_model=ProjectTimeSummary,
)
def project_time_summary_endpoint(
    agency_id: UUID,
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_project_time_summary(
        db=db,
        agency_id=agency_id,
        project_id=project_id,
        user_id=current_user.id,
    )