from sqlalchemy.orm import Session

from app.repositories.agency_membership import get_agency_membership
from app.repositories.project import get_project_by_id
from app.repositories.workspace import (
    get_agency_invitations,
    get_agency_members,
    get_project_members,
    get_user_workspaces,
)


def get_current_user_workspaces(db: Session, user):
    agency_rows, client_rows = get_user_workspaces(db, user.id)

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "agency_memberships": [
            {"agency_id": row[0], "agency_name": row[1], "role": row[2]}
            for row in agency_rows
        ],
        "client_memberships": [
            {
                "agency_id": row[0],
                "agency_name": row[1],
                "client_id": row[2],
                "client_name": row[3],
            }
            for row in client_rows
        ],
    }


def list_agency_members(db: Session, agency_id, current_user_id):
    membership = get_agency_membership(db, agency_id, current_user_id)
    if membership is None or membership.role != "agency_admin":
        raise PermissionError("Only agency administrators can view agency members")

    return [
        {
            "user_id": row[0],
            "name": row[1],
            "email": row[2],
            "role": row[3],
            "joined_at": row[4],
        }
        for row in get_agency_members(db, agency_id)
    ]


def list_agency_invitations(db: Session, agency_id, current_user_id):
    membership = get_agency_membership(db, agency_id, current_user_id)
    if membership is None or membership.role != "agency_admin":
        raise PermissionError("Only agency administrators can view invitations")

    return get_agency_invitations(db, agency_id)


def list_project_members(db: Session, agency_id, project_id, current_user_id):
    membership = get_agency_membership(db, agency_id, current_user_id)
    if membership is None or membership.role != "agency_admin":
        raise PermissionError("Only agency administrators can view project members")

    project = get_project_by_id(db, project_id, agency_id)
    if project is None:
        return None

    return [
        {
            "user_id": row[0],
            "name": row[1],
            "email": row[2],
            "assigned_at": row[3],
        }
        for row in get_project_members(db, agency_id, project_id)
    ]
