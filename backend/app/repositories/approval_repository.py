from uuid import UUID
from sqlalchemy import select, update, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.models.approval import Approval
from backend.app.schemas.common import ApprovalStatus
from backend.app.schemas.approval import ApprovalCreate

class ApprovalRepository:
    async def create(
        self,
        db: AsyncSession,
        user_id: UUID,
        approval_data: ApprovalCreate,
    )-> Approval:
        approval = Approval(
            user_id = user_id,
            **approval_data.model_dump()
        )
        db.add(approval)
        await db.flush()
        return approval

    async def get_by_id(
        self,
        db: AsyncSession,
        approval_id: UUID,
        user_id: UUID,
    )  -> Approval | None:

       query = select(Approval).where(
        Approval.id == approval_id,
        Approval.user_id == user_id,
       )  
       result = await db.execute(query)
       return result.scalar_one_or_none()

    async def get_all(
        self,
        db: AsyncSession,
        user_id: UUID,
        status: ApprovalStatus | None = None,
        skip: int=0,
        limit: int =20,
    )  ->list[Approval]:
        query = select(Approval).where(
            Approval.user_id == user_id
        )

        if status is not None: 
            query = query.where(
                Approval.status == status
            )

        query = (
            query.order_by(Approval.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(query)
        return list(result.scalars().all())
    
    async def get_by_id_for_update(
        self,
        db: AsyncSession,
        approval_id: UUID,
        user_id: UUID,
    ) -> Approval | None:

        query = (
            select(Approval)
            .where(
                Approval.id == approval_id,
                Approval.user_id == user_id,
            )
            .with_for_update()   
            .execution_options(populate_existing=True)
        )
## what is the use of .with_for_update()-- This generates a PostgreSQL row-level lock using SELECT ... FOR UPDATE.
#Suppose two execution requests arrive simultaneously for the same approval.
        result = await db.execute(query)

        return result.scalar_one_or_none()
   

    async def mark_executed(
        self,
        db: AsyncSession,
        approval: Approval,
        execution_result: dict,
    ) -> Approval:

        approval.status = ApprovalStatus.EXECUTED

        approval.executed_at = func.now()

        approval.execution_result = execution_result

        approval.error_message = None

        await db.flush()

        return approval


    async def mark_failed(
        self,
        db: AsyncSession,
        approval: Approval,
        error_message: str,
    ) -> Approval:

        approval.status = ApprovalStatus.FAILED

        approval.error_message = error_message

        approval.execution_result = None

        await db.flush()

        return approval

    async def decide(
        self,
        db: AsyncSession,
        approval_id: UUID,
        user_id: UUID,
        decision: ApprovalStatus,
    )-> bool:

       query = (
        update(Approval)
        .where(
            Approval.id == approval_id,
            Approval.user_id == user_id,
            Approval.status == ApprovalStatus.PENDING,
            or_(
                Approval.expires_at.is_(None),
                Approval.expires_at > func.now()
            )
        )
        .values(
            status = decision,
            decided_at = func.now()
        )
       )

       result = await db.execute(query)
       return result.rowcount == 1

approval_repository = ApprovalRepository()                