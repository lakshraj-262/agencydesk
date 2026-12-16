from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.time_entry import TimeEntry


def create_time_entry(
    db: Session,
    agency_id,
    task_id,
    user_id,
    duration_minutes: int,
    note: str | None,
    entry_date,
):
    entry = TimeEntry(
        agency_id=agency_id,
        task_id=task_id,
        user_id=user_id,
        duration_minutes=duration_minutes,
        note=note,
        entry_date=entry_date,
    )

    db.add(entry)
    db.commit()
    db.refresh(entry)

    return entry


def get_project_time_entries(
    db: Session,
    agency_id,
    project_id,
):
    query = (
        select(TimeEntry)
        .join(Task, TimeEntry.task_id == Task.id)
        .where(
            TimeEntry.agency_id == agency_id,
            Task.agency_id == agency_id,
            Task.project_id == project_id,
        )
        .order_by(TimeEntry.entry_date.desc(), TimeEntry.created_at.desc())
    )

    return list(db.scalars(query).all())


def get_project_total_minutes(
    db: Session,
    agency_id,
    project_id,
):
    query = (
        select(func.coalesce(func.sum(TimeEntry.duration_minutes), 0))
        .join(Task, TimeEntry.task_id == Task.id)
        .where(
            TimeEntry.agency_id == agency_id,
            Task.agency_id == agency_id,
            Task.project_id == project_id,
        )
    )

    return int(db.scalar(query) or 0)