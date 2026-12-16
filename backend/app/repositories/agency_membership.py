
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.agency_membership import AgencyMembership


def get_agency_membership(
    db: Session,
    agency_id,
    user_id,
) -> AgencyMembership | None:
    return db.scalar(
        select(AgencyMembership).where(
            AgencyMembership.agency_id == agency_id,
            AgencyMembership.user_id == user_id,
        )
    )


def create_agency_membership(
    db: Session,
    agency_id,
    user_id,
    role: str,
) -> AgencyMembership:
    membership = AgencyMembership(
        agency_id=agency_id,
        user_id=user_id,
        role=role,
    )

    db.add(membership)
    db.flush()

    return membership
