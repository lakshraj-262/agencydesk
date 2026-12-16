from uuid import UUID

from pydantic import BaseModel


class TaskCounts(BaseModel):
    todo: int = 0
    in_progress: int = 0
    completed: int = 0


class ProjectDashboard(BaseModel):
    project_id: UUID
    project_name: str
    task_counts: TaskCounts
    total_minutes: int | None = None
    total_hours: float | None = None


class DashboardResponse(BaseModel):
    agency_id: UUID
    role: str
    total_projects: int
    task_counts: TaskCounts
    total_minutes: int | None = None
    total_hours: float | None = None
    projects: list[ProjectDashboard]