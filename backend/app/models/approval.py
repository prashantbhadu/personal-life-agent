from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    JSON,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base
from backend.app.schemas.common import (
    ApprovalActionType,
    ApprovalStatus,
)


class Approval(Base):

    __tablename__ = "approvals"

    id: Mapped[UUID] = mapped_column(
        primary_key = True,
        default = uuid4
    )

     user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    conversation_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("conversations.id", ondelete="SET NULL"),
        nullable=True
    )

    action_type: Mapped[ApprovalActionType] = mapped_column(
        SAEnum(
            ApprovalActionType,
            name="approval_action_type",
            native_enum=False,
            values_callable=lambda enum: [e.value for e in enum],
            create_constraint=True
        ),
        nullable=False
    )

    summary: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    payload: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )

    status: Mapped[ApprovalStatus] = mapped_column(
        SAEnum(
            ApprovalStatus,
            name="approval_status",
            native_enum=False,
            values_callable=lambda enum: [e.value for e in enum],
            create_constraint=True
        ),
        default=ApprovalStatus.PENDING,
        nullable=False
    )

    idempotency_key: Mapped[str | None] = mapped_column(
        String(100),
        unique=True,
        nullable=True
    )

    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    decided_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    executed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    execution_result: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    user: Mapped["User"] = relationship(
        back_populates="approvals"
    )

    conversation: Mapped["Conversation | None"] = relationship()