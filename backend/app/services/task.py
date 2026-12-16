from sqlalchemy.orm import Session

from app.repositories.agency_membership import get_agency_membership
from app.repositories.client_contact import get_client_ids_for_user
from app.repositories.project import get_project_by_id
from app.repositories.project_member import get_project_membership
from app.repositories.task import (
    create_task,
    get_task_by_id,
    get_tasks_by_project,
    update_task,
)


def get_project_access(
    db: Session,
    agency_id,
    project_id,
    user_id,
):
    project = get_project_by_id(db, project_id, agency_id)

    if project is None:
        raise ValueError("Project not found in this agency")

    membership = get_agency_membership(db, agency_id, user_id)

    if membership is not None:
        if membership.role == "agency_admin":
            return project, "admin"

        if membership.role == "agency_member":
            project_membership = get_project_membership(
                db, agency_id, project_id, user_id
            )

            if project_membership is not None:
                return project, "member"

            raise PermissionError(
                "You are not assigned to this project"
            )

    client_ids = get_client_ids_for_user(db, agency_id, user_id)

    if project.client_id in client_ids:
        return project, "client"

    raise PermissionError("You do not have access to this project")


def create_project_task(
    db: Session,
    agency_id,
    project_id,
    current_user_id,
    data,
):
    project, role = get_project_access(
        db, agency_id, project_id, current_user_id
    )

    if role == "client":
        raise PermissionError("Client users cannot create tasks")

    if data.assignee_id is not None:
        assignee_membership = get_project_membership(
            db, agency_id, project_id, data.assignee_id
        )

        if assignee_membership is None:
            raise ValueError(
                "Assignee must be a member of this project"
            )

    try:
        task = create_task(
            db=db,
            agency_id=agency_id,
            project_id=project.id,
            title=data.title,
            description=data.description,
            status=data.status,
            priority=data.priority,
            assignee_id=data.assignee_id,
            due_date=data.due_date,
            visibility=data.visibility,
        )

        db.commit()
        db.refresh(task)
        return task

    except Exception:
        db.rollback()
        raise


def _task_to_dict(task, assignee_name):
    return {
        "id": task.id,
        "agency_id": task.agency_id,
        "project_id": task.project_id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "priority": task.priority,
        "assignee_id": task.assignee_id,
        "assignee_name": assignee_name,
        "due_date": task.due_date,
        "visibility": task.visibility,
    }


def list_project_tasks(
    db: Session,
    agency_id,
    project_id,
    current_user_id,
):
    _, role = get_project_access(
        db, agency_id, project_id, current_user_id
    )

    rows = get_tasks_by_project(db, agency_id, project_id)

    tasks = [
        _task_to_dict(task, assignee_name)
        for task, assignee_name in rows
    ]

    if role == "client":
        return [
            task for task in tasks
            if task["visibility"] == "client_visible"
        ]

    return tasks


def update_project_task(
    db: Session,
    agency_id,
    project_id,
    task_id,
    current_user_id,
    changes: dict,
):
    _, role = get_project_access(
        db, agency_id, project_id, current_user_id
    )

    if role == "client":
        raise PermissionError("Client users cannot update tasks")

    task = get_task_by_id(
        db, agency_id, project_id, task_id
    )

    if task is None:
        raise ValueError("Task not found in this project")

    if not changes:
        raise ValueError("No task fields provided for update")

    if "title" in changes and changes["title"] is None:
        raise ValueError("Task title cannot be null")

    if "status" in changes and changes["status"] is None:
        raise ValueError("Task status cannot be null")

    if "priority" in changes and changes["priority"] is None:
        raise ValueError("Task priority cannot be null")

    if "visibility" in changes and changes["visibility"] is None:
        raise ValueError("Task visibility cannot be null")

    if changes.get("assignee_id") is not None:
        assignee_membership = get_project_membership(
            db,
            agency_id,
            project_id,
            changes["assignee_id"],
        )

        if assignee_membership is None:
            raise ValueError(
                "Assignee must be a member of this project"
            )

    try:
        task = update_task(db, task, changes)
        db.commit()
        db.refresh(task)
        return task

    except Exception:
        db.rollback()
        raise