from datetime import date, datetime
from enum import StrEnum
from pydantic import BaseModel, Field

class EmailCategory(StrEnum):
    ACTION_REQUIRED = "action_required"
    REQUIRES_REPLY = "requires_reply"
    MEETING_OR_EVENT = "meeting_or_event"
    DEADLINE_OR_REMINDER = "deadline_or_reminder"
    INFORMATION = "information"
    PROMOTIONAL = "promotional"
    AUTOMATED_NOISE = "automated_noise"

class EmailPriority(StrEnum):
    LOW ="low"
    MEDIUM ="medium"
    HIGH = "high"
    CRITICAL = "critical"

class EmailCandidate(BaseModel):
    message_id: str 
    thread_id: str | None=None
    sender: str
    subject: str
    received_at: datetime
    snippet: str = Field(max_length=500)
    labels: list[str] = Field(default_factory = list)

class EmailClassification(BaseModel):
    category: EmailCategory
    priority: EmailPriority
    requires_action: bool
    requires_reply:bool
    deadline: date | None=None        