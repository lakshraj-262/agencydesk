import uuid
from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    CheckConstraint,
    Index,
    func,
    text,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Comment(Base):
    __tablename__ = "comments"

    __table_args__ = (
        ForeignKeyConstraint(
            ["agency_id", "task_id"],
            ["tasks.agency_id", "tasks.id"],
            name="fk_comment_task"
        ),
        CheckConstraint(
            "visibility IN ('internal', 'client_visible')",
            name="ck_comment_visibility"
        ),
        Index(
            "ix_comment_agency_task_created",
            "agency_id",
            "task_id",
            "created_at"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    agency_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        nullable=False
    )

    task_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        nullable=False
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id"),
        nullable=False
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    visibility: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'internal'")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )