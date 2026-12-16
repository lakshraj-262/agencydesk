from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.time_entry import TimeEntry


def get_task_counts_by_project(
    db: Session,
    agency_id,
    project_ids,
    client_only=False,
):
    query = (
        select(
            Task.project_id,
            Task.status,
            func.count(Task.id),
        )
        .where(
            Task.agency_id == agency_id,
            Task.project_id.in_(project_ids),
        )
        .group_by(Task.project_id, Task.status)
    )

    if client_only:
        query = query.where(Task.visibility == "client_visible")

    return db.execute(query).all()


def get_time_totals_by_project(
    db: Session,
    agency_id,
    project_ids,
):
    if not project_ids:
        return []

    query = (
        select(
            Task.project_id,
            func.coalesce(func.sum(TimeEntry.duration_minutes), 0),
        )
        .join(
            TimeEntry,
            (TimeEntry.task_id == Task.id)
            & (TimeEntry.agency_id == Task.agency_id),
        )
        .where(
            Task.agency_id == agency_id,
            Task.project_id.in_(project_ids),
        )
        .group_by(Task.project_id)
    )

    return db.execute(query).all()