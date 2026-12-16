from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.repositories.agency_membership import get_agency_membership
from app.repositories.project import get_project_by_id
from app.repositories.project_member import (
    create_project_membership,
    get_project_membership,
    remove_project_membership,
    unassign_member_tasks,
)


def assign_project_member(
    db: Session,
    agency_id,
    project_id,
    member_user_id,
    current_user_id,
):
    admin = get_agency_membership(db, agency_id, current_user_id)

    if admin is None or admin.role != "agency_admin":
        raise PermissionError(
            "Only agency administrators can manage project members"
        )

    project = get_project_by_id(db, project_id, agency_id)

    if project is None:
        raise ValueError("Project not found in this agency")

    member = get_agency_membership(
        db, agency_id, member_user_id
    )

    if member is None or member.role != "agency_member":
        raise ValueError(
            "The selected user is not an agency member"
        )

    existing = get_project_membership(
        db, agency_id, project_id, member_user_id
    )

    if existing is not None:
        raise ValueError("Member is already assigned to this project")

    try:
        membership = create_project_membership(
            db, agency_id, project_id, member_user_id
        )
        db.commit()
        db.refresh(membership)
        return membership

    except IntegrityError:
        db.rollback()
        raise ValueError("Member is already assigned to this project")


def remove_project_member(
    db: Session,
    agency_id,
    project_id,
    member_user_id,
    current_user_id,
):
    admin = get_agency_membership(db, agency_id, current_user_id)

    if admin is None or admin.role != "agency_admin":
        raise PermissionError(
            "Only agency administrators can manage project members"
        )

    project = get_project_by_id(db, project_id, agency_id)

    if project is None:
        raise ValueError("Project not found in this agency")

    membership = get_project_membership(
        db, agency_id, project_id, member_user_id
    )

    if membership is None:
        raise ValueError("Member is not assigned to this project")

    try:
        unassign_member_tasks(
            db, agency_id, project_id, member_user_id
        )

        remove_project_membership(db, membership)

        db.commit()

    except Exception:
        db.rollback()
        raise