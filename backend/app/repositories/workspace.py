from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.agency import Agency
from app.models.agency_membership import AgencyMembership
from app.models.client import Client
from app.models.client_contact import ClientContact
from app.models.invitation import Invitation
from app.models.project_member import ProjectMember
from app.models.user import User


def get_user_workspaces(db: Session, user_id):
    agency_rows = db.execute(
        select(
            AgencyMembership.agency_id,
            Agency.name,
            AgencyMembership.role,
        )
        .join(Agency, Agency.id == AgencyMembership.agency_id)
        .where(AgencyMembership.user_id == user_id)
        .order_by(Agency.name.asc())
    ).all()

    client_rows = db.execute(
        select(
            ClientContact.agency_id,
            Agency.name,
            ClientContact.client_id,
            Client.name,
        )
        .join(Client, Client.id == ClientContact.client_id)
        .join(Agency, Agency.id == ClientContact.agency_id)
        .where(ClientContact.user_id == user_id)
        .order_by(Agency.name.asc(), Client.name.asc())
    ).all()

    return agency_rows, client_rows


def get_agency_members(db: Session, agency_id):
    return list(
        db.execute(
            select(
                User.id,
                User.name,
                User.email,
                AgencyMembership.role,
                AgencyMembership.created_at,
            )
            .join(User, User.id == AgencyMembership.user_id)
            .where(AgencyMembership.agency_id == agency_id)
            .order_by(AgencyMembership.created_at.asc())
        ).all()
    )


def get_agency_invitations(db: Session, agency_id):
    return list(
        db.scalars(
            select(Invitation)
            .where(Invitation.agency_id == agency_id)
            .order_by(Invitation.created_at.desc())
        ).all()
    )


def get_project_members(db: Session, agency_id, project_id):
    return list(
        db.execute(
            select(
                User.id,
                User.name,
                User.email,
                ProjectMember.created_at,
            )
            .join(User, User.id == ProjectMember.user_id)
            .where(
                ProjectMember.agency_id == agency_id,
                ProjectMember.project_id == project_id,
            )
            .order_by(ProjectMember.created_at.asc())
        ).all()
    )
