from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProjectCreate(BaseModel):
    client_id: UUID
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None


class ProjectResponse(BaseModel):
    id: UUID
    agency_id: UUID
    client_id: UUID
    name: str
    description: str | None

    model_config = ConfigDict(from_attributes=True)