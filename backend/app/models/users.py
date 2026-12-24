from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.database.base import Base
class User(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default = uuid4
    )

    email: Mapped[str] = mapped_column(
        String(320),
        unique=True,
        index=True,
        nullable=False
    )
    is_active:Mapped[bool] = mapped_column(
        Boolean,
        default = True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    conversations: Mapped[list["Conversation"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )
    tasks: Mapped[list["Task"]] = relationship(
        back_populates="user",
        cascade = "all, delete-orphan"
    )
    
    approvals: Mapped[list["Approval"]] = relationship(
        back_populates= "user",
        cascade="all, delete-orphan"
    )

    oauth_connections: Mapped[list["OAuthConnection"]] = relationship(
        back_populates = "user",
        cascade = "all, delete-orphan"
    )

    email_sync_states: Mapped[list["EmailSyncState"]] = relationship(
    back_populates="user",
    cascade="all, delete-orphan"
    )

    processed_emails: Mapped[list["ProcessedEmail"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )

    tool_executions: Mapped[list["ToolExecution"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )