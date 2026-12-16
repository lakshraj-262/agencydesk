import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKeyConstraint,
    UniqueConstraint,
    func,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ProjectMember(Base):
    __tablename__ = "project_members"

    __table_args__ = (
        UniqueConstraint(
            "agency_id", "project_id", "user_id",
            name="uq_project_member"
        ),
        ForeignKeyConstraint(
            ["agency_id", "project_id"],
            ["projects.agency_id", "projects.id"],
            name="fk_project_member_project"
        ),
        ForeignKeyConstraint(
            ["agency_id", "user_id"],
            [
                "agency_memberships.agency_id",
                "agency_memberships.user_id",
            ],
            name="fk_project_member_membership"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    agency_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        nullable=False,
    )

    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        nullable=False,
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )