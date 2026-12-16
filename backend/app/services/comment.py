from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.agency_membership import AgencyMembership
from app.models.client_contact import ClientContact
from app.models.comment import Comment
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.task import Task
from app.models.user import User

from app.repositories.comment import (
    create_comment,
    get_comments_by_task,
)


def check_task_access(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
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

    membership = db.scalar(
        select(AgencyMembership).where(
            AgencyMembership.agency_id == agency_id,
            AgencyMembership.user_id == user_id,
        )
    )

    if membership:
        if membership.role == "agency_admin":
            return task, "agency_admin"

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
                    detail="Task not found",
                )

            return task, "agency_member"

    client_contact = db.scalar(
        select(ClientContact).where(
            ClientContact.agency_id == agency_id,
            ClientContact.client_id == project.client_id,
            ClientContact.user_id == user_id,
        )
    )

    if client_contact is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    if task.visibility != "client_visible":
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return task, "client_user"


def create_task_comment(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    user_id: UUID,
    content: str,
    visibility: str,
):
    task, role = check_task_access(
        db,
        agency_id,
        project_id,
        task_id,
        user_id,
    )

    if role == "client_user" and visibility != "client_visible":
        raise HTTPException(
            status_code=403,
            detail="Client users can only create client-visible comments",
        )

    comment = create_comment(
        db=db,
        agency_id=agency_id,
        task_id=task.id,
        user_id=user_id,
        content=content,
        visibility=visibility,
    )

    author = db.get(User, user_id)

    return {
        "id": comment.id,
        "agency_id": comment.agency_id,
        "task_id": comment.task_id,
        "user_id": comment.user_id,
        "content": comment.content,
        "visibility": comment.visibility,
        "created_at": comment.created_at,
        "author_name": author.name if author else None,
    }


def list_task_comments(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    user_id: UUID,
):
    task, role = check_task_access(
        db,
        agency_id,
        project_id,
        task_id,
        user_id,
    )

    return get_comments_by_task(
        db=db,
        agency_id=agency_id,
        task_id=task.id,
        client_only=(role == "client_user"),
    )