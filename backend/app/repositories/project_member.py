from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.project_member import ProjectMember
from app.models.task import Task


def get_project_membership(
    db: Session, agency_id, project_id, user_id
) -> ProjectMember | None:
    return db.scalar(
        select(ProjectMember).where(
            ProjectMember.agency_id == agency_id,
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
    )


def get_project_ids_for_user(db: Session, agency_id, user_id) -> list:
    return list(
        db.scalars(
            select(ProjectMember.project_id).where(
                ProjectMember.agency_id == agency_id,
                ProjectMember.user_id == user_id,
            )
        ).all()
    )


def create_project_membership(
    db: Session, agency_id, project_id, user_id
) -> ProjectMember:
    membership = ProjectMember(
        agency_id=agency_id,
        project_id=project_id,
        user_id=user_id,
    )
    db.add(membership)
    db.flush()
    return membership


def remove_project_membership(
    db: Session, membership: ProjectMember
) -> None:
    db.execute(
        delete(ProjectMember).where(
            ProjectMember.id == membership.id
        )
    )


def unassign_member_tasks(
    db: Session, agency_id, project_id, user_id
) -> None:
    db.query(Task).filter(
        Task.agency_id == agency_id,
        Task.project_id == project_id,
        Task.assignee_id == user_id,
    ).update(
        {Task.assignee_id: None},
        synchronize_session=False,
    )