from sqlalchemy.orm import Session

from app.repositories.agency_membership import get_agency_membership
from app.repositories.client import (
    create_client,
    get_clients_by_agency,
    get_clients_for_member,
)
from app.repositories.client_contact import get_client_ids_for_user
from app.repositories.client import get_client_by_id


def create_agency_client(
    db: Session,
    agency_id,
    current_user_id,
    name: str,
):
    membership = get_agency_membership(
        db,
        agency_id,
        current_user_id,
    )

    if membership is None or membership.role != "agency_admin":
        raise PermissionError("Only agency administrators can create clients")

    client = create_client(
        db=db,
        agency_id=agency_id,
        name=name,
    )

    db.commit()
    db.refresh(client)

    return client


def list_agency_clients(
    db: Session,
    agency_id,
    current_user_id,
):
    membership = get_agency_membership(
        db,
        agency_id,
        current_user_id,
    )

    if membership is not None:
        if membership.role == "agency_admin":
            return get_clients_by_agency(db, agency_id)

        if membership.role == "agency_member":
            return get_clients_for_member(
                db,
                agency_id,
                current_user_id,
            )

    client_ids = get_client_ids_for_user(
        db,
        agency_id,
        current_user_id,
    )

    return [
        client
        for client_id in client_ids
        if (client := get_client_by_id(db, client_id, agency_id)) is not None
    ]