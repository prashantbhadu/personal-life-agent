from datetime import datetime
from uuid import UUID
from pydantic import (
    BaseModel,
    Field,
    field_validator, ConfigDict
)

from backend.app.schemas.common import (
    TaskPriority,
    TaskStatus
)

class TaskCreate(BaseModel):
    title: str=Field(
        min_length=1,
        max_length=200
    )

    description: str | None = Field(
        default=None,
        max_length=2000
    )
    due_at:datetime | None=None
    priority: TaskPriority = TaskPriority.MEDIUM
    @field_validator("title")
    @classmethod
    def validate_title(cls, value:str):
        value = value.strip()
        if not value: 
            raise ValueError("Task title cannot be empty")
        return value
    @field_validator("due_at")
    @classmethod
    def validate_due_at(cls, value):
        if value is not None and value.tzinfo is None:
            raise ValueError("Due date must include a timezone")
        return value

class TaskUpdate(BaseModel):
    title: str | None=Field(
        default=None,
        max_length=200
    )
    due_at: datetime | None=None
    priority: TaskPriority | None=None
    status: TaskStatus | None=None

class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title:str
    description: str| None
    due_at: datetime| None
    priority: TaskPriority
    status: TaskStatus
    created_at: datetime
    updated_at: datetime
class TaskListResponse(BaseModel):
    total: int
    task: list[TaskResponse]    
