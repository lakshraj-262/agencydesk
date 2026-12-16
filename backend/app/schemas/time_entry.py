from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TimeEntryCreate(BaseModel):
    duration_minutes: int = Field(gt=0)
    note: str | None = Field(default=None, max_length=2000)
    entry_date: date


class TimeEntryResponse(BaseModel):
    id: UUID
    agency_id: UUID
    task_id: UUID
    user_id: UUID
    duration_minutes: int
    note: str | None
    entry_date: date
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProjectTimeSummary(BaseModel):
    project_id: UUID
    total_minutes: int
    total_hours: float