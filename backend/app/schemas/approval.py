from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from backend.app.schemas.common import (
    ApprovalActionType,
    ApprovalStatus,
)


class ApprovalCreate(BaseModel):
    conversation_id: UUID | None = None
    action_type: ApprovalActionType
    summary: str = Field(min_length=1, max_length=500)
    payload: dict
    idempotency_key: str | None = Field(
        default=None,
        max_length=100
    )
    expires_at: datetime | None = None


class ApprovalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    action_type: ApprovalActionType
    summary: str
    status: ApprovalStatus
    created_at: datetime
    expires_at: datetime | None = None
    decided_at: datetime | None = None


class ApprovalDecisionResponse(BaseModel):
    approval_id: UUID
    status: ApprovalStatus
    message: str