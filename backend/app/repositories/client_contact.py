from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.client_contact import ClientContact


def create_client_contact(
    db: Session,
    agency_id,
    client_id,
    user_id,
) -> ClientContact:
    contact = ClientContact(
        agency_id=agency_id,
        client_id=client_id,
        user_id=user_id,
    )
    db.add(contact)
    db.flush()
    return contact


def get_client_ids_for_user(
    db: Session,
    agency_id,
    user_id,
) -> list:
    return list(
        db.scalars(
            select(ClientContact.client_id).where(
                ClientContact.agency_id == agency_id,
                ClientContact.user_id == user_id,
            )
        ).all()
    )