from fastapi import APIRouter

from app.api.v1.routes import (
    auth,
    invitations,
    clients,
    projects,
    project_members,
    tasks,
    comments,
    time_entries,
    files,
    dashboard,
    agency_members,
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(invitations.router)
api_router.include_router(clients.router)
api_router.include_router(projects.router)
api_router.include_router(project_members.router)
api_router.include_router(tasks.router)
api_router.include_router(comments.router)
api_router.include_router(time_entries.router)
api_router.include_router(files.router)
api_router.include_router(dashboard.router)
api_router.include_router(agency_members.router)