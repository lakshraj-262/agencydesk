from pydantic import BaseModel, EmailStr, Field, ConfigDict
from uuid import UUID


class InvitationCreate(BaseModel):
    email: EmailStr
    role: str
    client_id: UUID | None = None


class InvitationAccept(BaseModel):
    token: str
    name: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=12, max_length=128)


class InvitationResponse(BaseModel):
    id: UUID
    email: EmailStr
    role: str
    status: str

    model_config = ConfigDict(from_attributes=True)

class ExistingInvitationAccept(BaseModel):
    token: str