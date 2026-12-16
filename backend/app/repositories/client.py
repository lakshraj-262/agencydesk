from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.client import Client


def get_client_by_id(
    db: Session,
    client_id,
    agency_id,
) -> Client | None:
    return db.scalar(
        select(Client).where(
            Client.id == client_id,
            Client.agency_id == agency_id,
        )
    )


def create_client(
    db: Session,
    agency_id,
    name: str,
) -> Client:
    client = Client(
        agency_id=agency_id,
        name=name.strip(),
    )

    db.add(client)
    db.flush()

    return client


def get_clients_by_agency(
    db: Session,
    agency_id,
) -> list[Client]:
    return list(
        db.scalars(
            select(Client)
            .where(Client.agency_id == agency_id)
            .order_by(Client.created_at.desc())
        ).all()
    )

def get_clients_for_member(
    db: Session,
    agency_id,
    user_id,
) -> list[Client]:
    return list(
        db.scalars(
            select(Client)
            .join(
                Project,
                (Project.client_id == Client.id)
                & (Project.agency_id == Client.agency_id),
            )
            .join(
                ProjectMember,
                (ProjectMember.project_id == Project.id)
                & (ProjectMember.agency_id == Project.agency_id),
            )
            .where(
                Client.agency_id == agency_id,
                ProjectMember.user_id == user_id,
            )
            .distinct()
            .order_by(Client.created_at.desc())
        ).all()
    )