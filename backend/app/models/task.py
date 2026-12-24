from datetime import datetime 
from uuid import UUID, uuid4
from sqlalchemy import (
    DateTime,
    Enum as SAEnum,
    String,
    Text,
    func,
    ForeignKey
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base

from backend.app.schemas.common import TaskPriority, TaskStatus

class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[UUID] = mapped_column(
        primary_key = True,
        default = uuid4
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable = False,
        index= True
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable = False
    )

    description: Mapped[str| None] = mapped_column(
        Text,
        nullable=True
    )

    due_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    ) 

    priority: Mapped[TaskPriority] = mapped_column(
        SAEnum(
            TaskPriority,
            name="task_priority",
            native_enum=False,
            values_callable = lambda enum: [e.value for e in enum],
            create_constraint = True
        ),
        default = TaskPriority.MEDIUM,
        nullable=False
    )

    status: Mapped[TaskStatus] = mapped_column(
        SAEnum(
            TaskStatus,
            name="task_status",
            native_enum=False,
            values_callable = lambda enum: [e.value for e in enum],
            create_constraint = True
        ),
        default = TaskStatus.PENDING,
        nullable=False,
        index=True
    )

    source_email_message_id: Mapped[str| None] = mapped_column(
        String(255),
        nullable=True
    )

    created_at:Mapped[datetime]=mapped_column(
        DateTime(timezone=True),
        server_default = func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    user: Mapped["User"] = relationship(
        back_populates="tasks"
    )