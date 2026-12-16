from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


FileVisibility = Literal["internal", "client_visible"]
ApprovalStatus = Literal["pending", "approved", "needs_changes"]


class FileResponse(BaseModel):
    id: UUID
    agency_id: UUID
    task_id: UUID
    uploaded_by: UUID
    file_name: str
    visibility: str
    approval_status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FileApprovalRequest(BaseModel):
    status: Literal["approved", "needs_changes"]
    note: str | None = Field(default=None, max_length=2000)


class FileApprovalHistoryResponse(BaseModel):
    id: UUID
    file_id: UUID
    reviewed_by: UUID
    status: str
    note: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)