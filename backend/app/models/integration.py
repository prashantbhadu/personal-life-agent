from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base


class OAuthConnection(Base):

    __tablename__ = "oauth_connections"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "provider",
            name="uq_user_oauth_provider"
        ),
    )

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    provider_account_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    access_token_encrypted: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    refresh_token_encrypted: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    token_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    scopes: Mapped[list] = mapped_column(
        JSON,
        default=list
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    user: Mapped["User"] = relationship(
        back_populates="oauth_connections"
    )


class EmailSyncState(Base):

    __tablename__ = "email_sync_state"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "provider",
            name="uq_email_sync_user_provider"
        ),
    )

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    provider: Mapped[str] = mapped_column(
        String(50),
        default="gmail",
        nullable=False
    )

    history_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    last_synced_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    sync_status: Mapped[str] = mapped_column(
        String(30),
        default="never_synced",
        nullable=False
    )

    user: Mapped["User"] = relationship(
        back_populates="email_sync_states"
    )


class ProcessedEmail(Base):

    __tablename__ = "processed_emails"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "gmail_message_id",
            name="uq_user_gmail_message"
        ),
        Index(
            "ix_processed_email_user_received",
            "user_id",
            "received_at"
        ),
    )

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    gmail_message_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    thread_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    sender: Mapped[str] = mapped_column(
        String(320),
        nullable=False
    )

    subject: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        default=""
    )

    snippet: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True
    )

    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    relevance_score: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    category: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    priority: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    requires_action: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    requires_reply: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    deadline: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    classification_data: Mapped[dict] = mapped_column(
        JSON,
        default=dict
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="processed",
        nullable=False
    )

    processed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    user: Mapped["User"] = relationship(
        back_populates="processed_emails"
    )