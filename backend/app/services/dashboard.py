from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.agency_membership import AgencyMembership
from app.models.client_contact import ClientContact
from app.models.project import Project
from app.models.project_member import ProjectMember

from app.repositories.dashboard import (
    get_task_counts_by_project,
    get_time_totals_by_project,
)


def get_dashboard_data(
    db: Session,
    agency_id: UUID,
    user_id: UUID,
):
    membership = db.scalar(
        select(AgencyMembership).where(
            AgencyMembership.agency_id == agency_id,
            AgencyMembership.user_id == user_id,
        )
    )

    client_only = False

    if membership is not None and membership.role == "agency_admin":
        role = "agency_admin"

        projects = list(
            db.scalars(
                select(Project).where(
                    Project.agency_id == agency_id
                )
            ).all()
        )

    elif membership is not None and membership.role == "agency_member":
        role = "agency_member"

        projects = list(
            db.scalars(
                select(Project)
                .join(
                    ProjectMember,
                    ProjectMember.project_id == Project.id,
                )
                .where(
                    Project.agency_id == agency_id,
                    ProjectMember.agency_id == agency_id,
                    ProjectMember.user_id == user_id,
                )
            ).all()
        )

    else:
        role = "client_user"
        client_only = True

        client_contacts = list(
            db.scalars(
                select(ClientContact).where(
                    ClientContact.agency_id == agency_id,
                    ClientContact.user_id == user_id,
                )
            ).all()
        )

        if not client_contacts:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this agency dashboard",
            )

        client_ids = [contact.client_id for contact in client_contacts]

        projects = list(
            db.scalars(
                select(Project).where(
                    Project.agency_id == agency_id,
                    Project.client_id.in_(client_ids),
                )
            ).all()
        )

    project_ids = [project.id for project in projects]

    task_rows = get_task_counts_by_project(
        db=db,
        agency_id=agency_id,
        project_ids=project_ids,
        client_only=client_only,
    )

    task_counts_by_project = {}

    for project_id, status, count in task_rows:
        task_counts_by_project.setdefault(
            project_id,
            {
                "todo": 0,
                "in_progress": 0,
                "completed": 0,
            },
        )

        if status in ("todo", "in_progress", "completed"):
            task_counts_by_project[project_id][status] = count

    total_counts = {
        "todo": 0,
        "in_progress": 0,
        "completed": 0,
    }

    time_by_project = {}

    if not client_only:
        time_rows = get_time_totals_by_project(
            db=db,
            agency_id=agency_id,
            project_ids=project_ids,
        )

        time_by_project = {
            project_id: int(total_minutes)
            for project_id, total_minutes in time_rows
        }

    project_results = []

    for project in projects:
        counts = task_counts_by_project.get(
            project.id,
            {
                "todo": 0,
                "in_progress": 0,
                "completed": 0,
            },
        )

        for status in total_counts:
            total_counts[status] += counts[status]

        project_minutes = time_by_project.get(project.id, 0)

        project_results.append({
            "project_id": project.id,
            "project_name": project.name,
            "task_counts": counts,
            "total_minutes": None if client_only else project_minutes,
            "total_hours": (
                None
                if client_only
                else round(project_minutes / 60, 2)
            ),
        })

    total_minutes = (
        None
        if client_only
        else sum(time_by_project.values())
    )

    return {
        "agency_id": agency_id,
        "role": role,
        "total_projects": len(projects),
        "task_counts": total_counts,
        "total_minutes": total_minutes,
        "total_hours": (
            None
            if client_only
            else round(total_minutes / 60, 2)
        ),
        "projects": project_results,
    }