import uuid
from datetime import datetime

from sqlalchemy import (
    String, Text, DateTime, ForeignKeyConstraint,
    UniqueConstraint, func, Uuid
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Project(Base):
    __tablename__ = "projects"

    __table_args__ = (
        UniqueConstraint(
            "agency_id", "id",
            name="uq_project_agency_id"
        ),
        ForeignKeyConstraint(
            ["agency_id", "client_id"],
            ["clients.agency_id", "clients.id"],
            name="fk_project_client_agency"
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

    client_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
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