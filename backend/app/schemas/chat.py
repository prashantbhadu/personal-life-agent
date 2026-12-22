from uuid import UUID
from pydantic import BaseModel, Field, field_validator
from backend.app.schemas.common import(ChatStatus, ApprovalActionType)

class ChatRequest(BaseModel):
    thread_id: UUID | None=None
    message: str = Field(
        min_length=1,
        max_length=4000
    )
    @field_validator("message")
    @classmethod
    def validate_message(cls, value:str):
        value = value.strip()
        if not value:
            raise ValueError("Message cannot be empty")
        return value
class ApprovalSummary(BaseModel):
    id:UUID
    action_type: ApprovalActionType
    summary: str

class ChatResponse(BaseModel):
    thread_id: UUID
    assistant_message: str
    approval: ApprovalSummary | None=None
    clarification_question: str | None = None

