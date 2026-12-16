import uuid
from datetime import datetime

from sqlalchemy import (
    String, DateTime, ForeignKey, UniqueConstraint,
    CheckConstraint, func, Uuid
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class AgencyMembership(Base):
    __tablename__ = "agency_memberships"

    __table_args__ = (
        UniqueConstraint(
            "agency_id", "user_id",
            name="uq_agency_membership"
        ),
        CheckConstraint(
            "role IN ('agency_admin', 'agency_member')",
            name="ck_agency_membership_role"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    agency_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("agencies.id"),
        nullable=False
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id"),
        nullable=False
    )

    role: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )