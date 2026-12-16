import uuid
from datetime import date, datetime

from sqlalchemy import (
    String,
    Text,
    Date,
    DateTime,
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


class Task(Base):
    __tablename__ = "tasks"

    __table_args__ = (
        UniqueConstraint(
            "agency_id", "id",
            name="uq_task_agency_id"
        ),
        ForeignKeyConstraint(
            ["agency_id", "project_id"],
            ["projects.agency_id", "projects.id"],
            name="fk_task_project"
        ),
        ForeignKeyConstraint(
            ["agency_id", "project_id", "assignee_id"],
            [
                "project_members.agency_id",
                "project_members.project_id",
                "project_members.user_id",
            ],
            name="fk_task_assignee"
        ),
        CheckConstraint(
            "status IN ('todo', 'in_progress', 'completed')",
            name="ck_task_status"
        ),
        CheckConstraint(
            "priority IN ('low', 'medium', 'high')",
            name="ck_task_priority"
        ),
        CheckConstraint(
            "visibility IN ('internal', 'client_visible')",
            name="ck_task_visibility"
        ),
        Index("ix_task_agency_project", "agency_id", "project_id"),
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

    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'todo'")
    )

    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'medium'")
    )

    assignee_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        nullable=True
    )

    due_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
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