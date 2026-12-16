from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.agency_membership import AgencyMembership
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.task import Task

from app.repositories.time_entry import (
    create_time_entry,
    get_project_time_entries,
    get_project_total_minutes,
)


def check_staff_project_access(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    user_id: UUID,
):
    project = db.scalar(
        select(Project).where(
            Project.id == project_id,
            Project.agency_id == agency_id,
        )
    )

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found",
        )

    membership = db.scalar(
        select(AgencyMembership).where(
            AgencyMembership.agency_id == agency_id,
            AgencyMembership.user_id == user_id,
        )
    )

    if membership is None:
        raise HTTPException(
            status_code=403,
            detail="Only agency staff can access time entries",
        )

    if membership.role == "agency_member":
        project_membership = db.scalar(
            select(ProjectMember).where(
                ProjectMember.agency_id == agency_id,
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user_id,
            )
        )

        if project_membership is None:
            raise HTTPException(
                status_code=404,
                detail="Project not found",
            )

    elif membership.role != "agency_admin":
        raise HTTPException(
            status_code=403,
            detail="Only agency staff can access time entries",
        )

    return project


def create_task_time_entry(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    user_id: UUID,
    duration_minutes: int,
    note: str | None,
    entry_date,
):
    check_staff_project_access(
        db, agency_id, project_id, user_id
    )

    task = db.scalar(
        select(Task).where(
            Task.id == task_id,
            Task.agency_id == agency_id,
            Task.project_id == project_id,
        )
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return create_time_entry(
        db=db,
        agency_id=agency_id,
        task_id=task_id,
        user_id=user_id,
        duration_minutes=duration_minutes,
        note=note,
        entry_date=entry_date,
    )


def list_project_time_entries(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    user_id: UUID,
):
    check_staff_project_access(
        db, agency_id, project_id, user_id
    )

    return get_project_time_entries(
        db, agency_id, project_id
    )


def get_project_time_summary(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    user_id: UUID,
):
    check_staff_project_access(
        db, agency_id, project_id, user_id
    )

    total_minutes = get_project_total_minutes(
        db, agency_id, project_id
    )

    return {
        "project_id": project_id,
        "total_minutes": total_minutes,
        "total_hours": round(total_minutes / 60, 2),
    }