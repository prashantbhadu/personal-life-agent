from datetime import datetime, timezone
from uuid import UUID
from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

from backend.app.schemas.common import (
    ApprovalActionType,
    ApprovalStatus,
)


class ApprovalCreate(BaseModel):

    conversation_id: UUID | None = None

    action_type: ApprovalActionType

    summary: str = Field(
        min_length=1,
        max_length=500
    )

    payload: dict[str, Any]

    idempotency_key: str | None = Field(
        default=None,
        max_length=100
    )

    expires_at: datetime | None = None

    @field_validator("summary")
    @classmethod
    def validate_summary(cls, v: str) -> str:
        v = v.strip()

        if not v:
            raise ValueError("Summary cannot be empty")

        return v

    @field_validator("expires_at")
    @classmethod
    def validate_expires_at(
        cls, v: datetime | None
    ) -> datetime | None:

        if v is None:
            return v

        if v.utcoffset() is None:
            raise ValueError(
                "expires_at must include timezone information"
            )

        if v <= datetime.now(timezone.utc):
            raise ValueError(
                "expires_at must be in the future"
            )

        return v


class ApprovalResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: UUID

    user_id: UUID

    conversation_id: UUID | None

    action_type: ApprovalActionType

    summary: str

    payload: dict[str, Any]

    status: ApprovalStatus

    idempotency_key: str | None

    expires_at: datetime | None

    decided_at: datetime | None

    executed_at: datetime | None

    execution_result: dict[str, Any] | None

    error_message: str | None

    created_at: datetime


class ApprovalDecisionResponse(BaseModel):

    approval_id: UUID

    status: ApprovalStatus

    message: str