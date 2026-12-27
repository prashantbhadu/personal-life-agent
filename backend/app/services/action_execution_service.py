from datetime import datetime, timezone
from uuid import UUID

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.repositories.approval_repository import (
    approval_repository,
)

from backend.app.services.task_service import (
    task_service,
    TaskNotFoundError,
)

from backend.app.services.approval_service import (
    ApprovalNotFoundError,
    ApprovalExpiredError,
)

from backend.app.schemas.common import (
    ApprovalActionType,
    ApprovalStatus,
)

from backend.app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
)


class ApprovalNotApprovedError(Exception):
    pass


class UnsupportedActionError(Exception):
    pass


class InvalidActionPayloadError(Exception):
    pass


class ActionExecutionService:

    def __init__(self):
        self.repository = approval_repository
        self.task_service = task_service

    async def execute_approval(
        self,
        db: AsyncSession,
        approval_id: UUID,
        user_id: UUID,
    ):

        try:
            # 1. Retrieve and lock approval
            approval = await self.repository.get_by_id_for_update(
                db=db,
                approval_id=approval_id,
                user_id=user_id,
            )

            if approval is None:
                raise ApprovalNotFoundError(
                    "Approval not found"
                )

            # 2. Prevent duplicate execution
            if approval.status == ApprovalStatus.EXECUTED:
                await db.commit()
                await db.refresh(approval)
                return approval

            # 3. Verify approval status
            if approval.status != ApprovalStatus.APPROVED:
                raise ApprovalNotApprovedError(
                    f"Cannot execute approval with status "
                    f"{approval.status.value}"
                )

            # 4. Verify expiration
            if (
                approval.expires_at is not None
                and approval.expires_at <= datetime.now(timezone.utc)
            ):
                raise ApprovalExpiredError(
                    "Approval has expired"
                )

            # 5. Execute action inside a savepoint
            try:
                async with db.begin_nested():

                    execution_result = await self._execute_action(
                        db=db,
                        user_id=user_id,
                        action_type=approval.action_type,
                        payload=approval.payload,
                    )

                    await self.repository.mark_executed(
                        db=db,
                        approval=approval,
                        execution_result=execution_result,
                    )

            except (
                ValidationError,
                InvalidActionPayloadError,
                UnsupportedActionError,
                TaskNotFoundError,
            ) as exc:

                # Savepoint has already rolled back.
                # Refresh approval before recording failure.
                await db.refresh(approval)

                await self.repository.mark_failed(
                    db=db,
                    approval=approval,
                    error_message=str(exc),
                )

            # 6. Commit final transaction
            await db.commit()
            await db.refresh(approval)

            return approval

        except Exception:
            await db.rollback()
            raise

    async def _execute_action(
        self,
        db: AsyncSession,
        user_id: UUID,
        action_type: ApprovalActionType,
        payload: dict,
    ) -> dict:

        if action_type == ApprovalActionType.CREATE_TASK:

            return await self._execute_create_task(
                db=db,
                user_id=user_id,
                payload=payload,
            )

        elif action_type == ApprovalActionType.UPDATE_TASK:

            return await self._execute_update_task(
                db=db,
                user_id=user_id,
                payload=payload,
            )

        else:
            raise UnsupportedActionError(
                f"Action {action_type.value} "
                f"is not supported yet"
            )

    async def _execute_create_task(
        self,
        db: AsyncSession,
        user_id: UUID,
        payload: dict,
    ) -> dict:

        task_data = TaskCreate.model_validate(payload)

        task = await self.task_service.create_task(
            db=db,
            user_id=user_id,
            task_data=task_data,
            auto_commit=False,
        )

        return TaskResponse.model_validate(
            task
        ).model_dump(mode="json")

    async def _execute_update_task(
        self,
        db: AsyncSession,
        user_id: UUID,
        payload: dict,
    ) -> dict:

        # Copy payload to avoid modifying stored approval
        data = payload.copy()

        task_id = data.pop("task_id", None)

        if task_id is None:
            raise InvalidActionPayloadError(
                "task_id is required for updating a task"
            )

        try:
            task_id = UUID(str(task_id))

        except (ValueError, TypeError):
            raise InvalidActionPayloadError(
                "Invalid task_id"
            )

        if not data:
            raise InvalidActionPayloadError(
                "No task update fields provided"
            )

        update_data = TaskUpdate.model_validate(data)

        if not update_data.model_fields_set:
            raise InvalidActionPayloadError(
                "No recognized task update fields provided"
            )

        task = await self.task_service.update_task(
            db=db,
            task_id=task_id,
            user_id=user_id,
            update_data=update_data,
            auto_commit=False,
        )

        return TaskResponse.model_validate(
            task
        ).model_dump(mode="json")


action_execution_service = ActionExecutionService()