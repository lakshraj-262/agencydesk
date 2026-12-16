from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.client_contact import ClientContact


def get_project_by_id(db: Session, project_id, agency_id):
    return db.scalar(
        select(Project).where(
            Project.id == project_id,
            Project.agency_id == agency_id,
        )
    )


def create_project(
    db: Session,
    agency_id,
    client_id,
    name: str,
    description: str | None,
):
    project = Project(
        agency_id=agency_id,
        client_id=client_id,
        name=name.strip(),
        description=description,
    )
    db.add(project)
    db.flush()
    return project


def get_projects_by_agency(db: Session, agency_id):
    return list(
        db.scalars(
            select(Project)
            .where(Project.agency_id == agency_id)
            .order_by(Project.created_at.desc())
        ).all()
    )


def get_projects_for_member(db: Session, agency_id, user_id):
    return list(
        db.scalars(
            select(Project)
            .join(
                ProjectMember,
                (ProjectMember.project_id == Project.id)
                & (ProjectMember.agency_id == Project.agency_id),
            )
            .where(
                Project.agency_id == agency_id,
                ProjectMember.user_id == user_id,
            )
            .order_by(Project.created_at.desc())
        ).all()
    )


def get_projects_for_client(db: Session, agency_id, user_id):
    return list(
        db.scalars(
            select(Project)
            .join(
                ClientContact,
                (ClientContact.client_id == Project.client_id)
                & (ClientContact.agency_id == Project.agency_id),
            )
            .where(
                Project.agency_id == agency_id,
                ClientContact.user_id == user_id,
            )
            .order_by(Project.created_at.desc())
        ).all()
    )