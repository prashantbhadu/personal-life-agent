from datetime import datetime
from uuid import UUID
from pydantic import BaseModel 
from backend.app.schemas.common import(
    ApprovalActionType,
    ApprovalStatus
)

class ApprovalResponse(BaseModel):
    id: UUID
    action_type: ApprovalActionType
    summary: str
    status: ApprovalStatus
    created_at: datetime
    expires_at: datetime | None=None

class ApprovalDecisionResponse(BaseModel):
    approval_id : UUID
    status: ApprovalStatus
    message: str    