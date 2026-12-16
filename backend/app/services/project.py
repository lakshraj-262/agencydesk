from sqlalchemy.orm import Session

from app.repositories.agency_membership import get_agency_membership
from app.repositories.client import get_client_by_id
from app.repositories.project import (
    create_project,
    get_projects_by_agency,
    get_projects_for_member,
    get_projects_for_client,
)


def create_agency_project(
    db: Session,
    agency_id,
    current_user_id,
    client_id,
    name: str,
    description: str | None,
):
    membership = get_agency_membership(db, agency_id, current_user_id)

    if membership is None or membership.role != "agency_admin":
        raise PermissionError("Only agency administrators can create projects")

    client = get_client_by_id(db, client_id, agency_id)

    if client is None:
        raise ValueError("Client not found in this agency")

    project = create_project(
        db=db,
        agency_id=agency_id,
        client_id=client_id,
        name=name,
        description=description,
    )

    db.commit()
    db.refresh(project)
    return project


def list_agency_projects(db: Session, agency_id, current_user_id):
    membership = get_agency_membership(db, agency_id, current_user_id)

    if membership is not None:
        if membership.role == "agency_admin":
            return get_projects_by_agency(db, agency_id)

        if membership.role == "agency_member":
            return get_projects_for_member(db, agency_id, current_user_id)

    return get_projects_for_client(db, agency_id, current_user_id)