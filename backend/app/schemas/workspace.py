from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AgencyWorkspaceResponse(BaseModel):
    agency_id: UUID
    agency_name: str
    role: str


class ClientWorkspaceResponse(BaseModel):
    agency_id: UUID
    agency_name: str
    client_id: UUID
    client_name: str


class CurrentUserResponse(BaseModel):
    id: UUID
    name: str
    email: str
    agency_memberships: list[AgencyWorkspaceResponse]
    client_memberships: list[ClientWorkspaceResponse]


class AgencyMemberResponse(BaseModel):
    user_id: UUID
    name: str
    email: str
    role: str
    joined_at: datetime


class ProjectMemberResponse(BaseModel):
    user_id: UUID
    name: str
    email: str
    assigned_at: datetime


class AdminInvitationResponse(BaseModel):
    id: UUID
    agency_id: UUID
    email: str
    role: str
    client_id: UUID | None
    status: str
    expires_at: datetime
    created_at: datetime
    accepted_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
