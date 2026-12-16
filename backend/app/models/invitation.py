import uuid
from datetime import datetime

from sqlalchemy import (
    String,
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


class Invitation(Base):
    __tablename__ = "invitations"

    __table_args__ = (
        ForeignKeyConstraint(
            ["agency_id", "client_id"],
            ["clients.agency_id", "clients.id"],
            name="fk_invitation_client"
        ),
        CheckConstraint(
            """
            (role = 'client_user' AND client_id IS NOT NULL)
            OR
            (role IN ('agency_admin', 'agency_member') AND client_id IS NULL)
            """,
            name="ck_invitation_role_client"
        ),
        CheckConstraint(
            "status IN ('pending', 'accepted', 'expired', 'revoked')",
            name="ck_invitation_status"
        ),
        Index(
            "ix_invitation_agency_email",
            "agency_id",
            "email"
        ),
        Index(
            "uq_pending_staff_invitation",
            "agency_id",
            text("lower(email)"),
            "role",
            unique=True,
            postgresql_where=text(
                "status = 'pending' AND client_id IS NULL"
            )
        ),
        Index(
            "uq_pending_client_invitation",
            "agency_id",
            text("lower(email)"),
            "client_id",
            unique=True,
            postgresql_where=text(
                "status = 'pending' AND client_id IS NOT NULL"
            )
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

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    role: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    client_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        nullable=True
    )

    token_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'pending'")
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    invited_by: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id"),
        nullable=False
    )

    accepted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )