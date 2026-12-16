from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ClientCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)


class ClientResponse(BaseModel):
    id: UUID
    agency_id: UUID
    name: str

    model_config = ConfigDict(from_attributes=True)