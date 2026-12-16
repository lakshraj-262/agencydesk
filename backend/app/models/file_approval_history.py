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
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class FileApprovalHistory(Base):
    __tablename__ = "file_approval_history"

    __table_args__ = (
        ForeignKeyConstraint(
            ["agency_id", "file_id"],
            ["files.agency_id", "files.id"],
            name="fk_file_approval_file"
        ),
        CheckConstraint(
            "status IN ('approved', 'needs_changes')",
            name="ck_file_approval_history_status"
        ),
        Index(
            "ix_file_approval_agency_file",
            "agency_id",
            "file_id"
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

    file_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        nullable=False
    )

    reviewed_by: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id"),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    note: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )