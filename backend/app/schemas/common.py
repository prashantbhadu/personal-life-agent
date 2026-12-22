from concurrent.futures._base import PENDING
from enum import StrEnum
class TaskPriority(StrEnum):
    LOW="low"
    MEDIUM="medium"
    HIGH="high"

class TaskStatus(StrEnum):
    PENDING="pending"
    COMPLETED="completed"
    DISMISSED="dismissed"

class ChatStatus(StrEnum):
    COMPLETED="completed"
    APPROVAL_REQUIRED="approval_required"
    NEEDS_CLARIFICATION="needs_clarification"     

class ApprovalActionType(StrEnum):
    CREATE_TASK = "create_task"
    UPDATE_TASK = "update_task"
    CREATE_CALENDAR_EVENT = "create_calendar_event"
    CREATE_EMAIL_DRAFT = "create_email_draft"


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTED = "executed"
    FAILED = "failed"