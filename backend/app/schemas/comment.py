from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


CommentVisibility = Literal["internal", "client_visible"]


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=5000)
    visibility: CommentVisibility = "internal"


class CommentResponse(BaseModel):
    id: UUID
    agency_id: UUID
    task_id: UUID
    user_id: UUID
    content: str
    visibility: str
    created_at: datetime
    author_name: str | None = None

    model_config = ConfigDict(from_attributes=True)