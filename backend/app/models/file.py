import uuid
from datetime import datetime

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    CheckConstraint,
    UniqueConstraint,
    Index,
    func,
    text,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class File(Base):
    __tablename__ = "files"

    __table_args__ = (
        UniqueConstraint(
            "agency_id", "id",
            name="uq_file_agency_id"
        ),
        ForeignKeyConstraint(
            ["agency_id", "task_id"],
            ["tasks.agency_id", "tasks.id"],
            name="fk_file_task"
        ),
        CheckConstraint(
            "visibility IN ('internal', 'client_visible')",
            name="ck_file_visibility"
        ),
        CheckConstraint(
            "approval_status IN ('pending', 'approved', 'needs_changes')",
            name="ck_file_approval_status"
        ),
        Index(
            "ix_file_agency_task",
            "agency_id",
            "task_id"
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

    uploaded_by: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id"),
        nullable=False
    )

    file_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    storage_key: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        unique=True
    )

    visibility: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'internal'")
    )

    approval_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'pending'")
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