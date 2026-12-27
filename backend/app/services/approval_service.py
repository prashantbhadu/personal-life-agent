from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.repositories.approval_repository import (
    approval_repository,
)

from backend.app.repositories.conversation_repository import (
    conversation_repository,
)

from backend.app.schemas.approval import (
    ApprovalCreate,
)

from backend.app.schemas.common import ApprovalStatus


class ApprovalNotFoundError(Exception):
    pass


class ApprovalAlreadyDecidedError(Exception):
    pass


class ApprovalExpiredError(Exception):
    pass


class ConversationNotFoundError(Exception):
    pass

class ApprovalService:

    def __init__(self):
        self.repository = approval_repository
        self.conversation_repository = conversation_repository

    async def create_approval(
        self,
        db: AsyncSession,
        user_id: UUID,
        approval_data: ApprovalCreate,
    ):

        try:
            # Verify conversation ownership if conversation_id is provided
            if approval_data.conversation_id is not None:

                conversation = await self.conversation_repository.get_by_id(
                    db=db,
                    conversation_id=approval_data.conversation_id,
                    user_id=user_id,
                )

                if conversation is None:
                    raise ConversationNotFoundError(
                        "Conversation not found"
                    )

            approval = await self.repository.create(
                db=db,
                user_id=user_id,
                approval_data=approval_data,
            )

            await db.commit()
            await db.refresh(approval)

            return approval

        except Exception:
            await db.rollback()
            raise

    async def get_approval(
        self,
        db: AsyncSession,
        approval_id: UUID,
        user_id: UUID,
    ):

        approval = await self.repository.get_by_id(
            db=db,
            approval_id=approval_id,
            user_id=user_id,
        )

        if approval is None:
            raise ApprovalNotFoundError("Approval not found")

        return approval    

    async def get_all_approvals(
        self,
        db: AsyncSession,
        user_id: UUID,
        status: ApprovalStatus | None = None,
        skip: int = 0,
        limit: int = 20,
    ):

        return await self.repository.get_all(
            db=db,
            user_id=user_id,
            status=status,
            skip=skip,
            limit=limit,
        )

    async def approve_approval(
        self,
        db: AsyncSession,
        approval_id: UUID,
        user_id: UUID,
    ):

        approval = await self.get_approval(
            db=db,
            approval_id=approval_id,
            user_id=user_id,
        )

        # Check whether approval has already been decided
        if approval.status != ApprovalStatus.PENDING:
            raise ApprovalAlreadyDecidedError(
                f"Approval is already {approval.status.value}"
            )

        # Check expiration
        if (
            approval.expires_at is not None
            and approval.expires_at <= datetime.now(timezone.utc)
        ):
            raise ApprovalExpiredError("Approval has expired")

        try:
            updated = await self.repository.decide(
                db=db,
                approval_id=approval_id,
                user_id=user_id,
                decision=ApprovalStatus.APPROVED,
            )

            if not updated:
                raise ApprovalAlreadyDecidedError(
                    "Approval was already decided or has expired"
                )

            await db.commit()

            return await self.get_approval(
                db=db,
                approval_id=approval_id,
                user_id=user_id,
            )

        except Exception:
            await db.rollback()
            raise

    async def reject_approval(
        self,
        db: AsyncSession,
        approval_id: UUID,
        user_id: UUID,
    ):

        approval = await self.get_approval(
            db=db,
            approval_id=approval_id,
            user_id=user_id,
        )

        if approval.status != ApprovalStatus.PENDING:
            raise ApprovalAlreadyDecidedError(
                f"Approval is already {approval.status.value}"
            )

        if (
            approval.expires_at is not None
            and approval.expires_at <= datetime.now(timezone.utc)
        ):
            raise ApprovalExpiredError("Approval has expired")

        try:
            updated = await self.repository.decide(
                db=db,
                approval_id=approval_id,
                user_id=user_id,
                decision=ApprovalStatus.REJECTED,
            )

            if not updated:
                raise ApprovalAlreadyDecidedError(
                    "Approval was already decided or has expired"
                )

            await db.commit()

            return await self.get_approval(
                db=db,
                approval_id=approval_id,
                user_id=user_id,
            )

        except Exception:
            await db.rollback()
            raise            

approval_service = ApprovalService()