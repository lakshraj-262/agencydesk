from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.user import User


def create_task(
    db: Session,
    agency_id,
    project_id,
    title,
    description,
    status,
    priority,
    assignee_id,
    due_date,
    visibility,
) -> Task:
    task = Task(
        agency_id=agency_id,
        project_id=project_id,
        title=title.strip(),
        description=description,
        status=status,
        priority=priority,
        assignee_id=assignee_id,
        due_date=due_date,
        visibility=visibility,
    )
    db.add(task)
    db.flush()
    return task


def get_task_by_id(db: Session, agency_id, project_id, task_id):
    return db.scalar(
        select(Task).where(
            Task.id == task_id,
            Task.agency_id == agency_id,
            Task.project_id == project_id,
        )
    )


def get_tasks_by_project(db: Session, agency_id, project_id):
    """Return tasks for a project together with the assignee's display name.

    Returns a list of ``(Task, assignee_name | None)`` tuples so the caller can
    render who each task is assigned to without an N+1 query.
    """
    rows = db.execute(
        select(Task, User.name)
        .outerjoin(User, User.id == Task.assignee_id)
        .where(
            Task.agency_id == agency_id,
            Task.project_id == project_id,
        )
        .order_by(Task.created_at.desc())
    ).all()

    return [(task, name) for task, name in rows]


def update_task(db: Session, task: Task, changes: dict) -> Task:
    for field, value in changes.items():
        setattr(task, field, value)

    db.flush()
    return task