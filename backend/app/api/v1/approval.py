from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    Header,
    HTTPException,
    Query,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database.session import get_db

from backend.app.schemas.approval import (
    ApprovalCreate,
    ApprovalResponse,
    ApprovalDecisionResponse,
)
from backend.app.schemas.common import ApprovalStatus

from backend.app.services.approval_service import (
    approval_service,
    ApprovalNotFoundError,
    ApprovalAlreadyDecidedError,
    ApprovalExpiredError,
    ConversationNotFoundError,
)
from backend.app.services.action_execution_service import (
    action_execution_service,
    ApprovalNotApprovedError,
)


router = APIRouter()


# Temporary development authentication
async def get_dev_user_id(
    user_id: UUID = Header(alias="X-User-ID"),
) -> UUID:
    return user_id


# 1. Create approval
@router.post(
    "",
    response_model=ApprovalResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_approval(
    approval_data: ApprovalCreate,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        return await approval_service.create_approval(
            db=db,
            user_id=user_id,
            approval_data=approval_data,
        )

    except ConversationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


# 2. Get all approvals
@router.get(
    "",
    response_model=list[ApprovalResponse],
)
async def get_all_approvals(
    approval_status: ApprovalStatus | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    return await approval_service.get_all_approvals(
        db=db,
        user_id=user_id,
        status=approval_status,
        skip=skip,
        limit=limit,
    )


# 3. Get approval by ID
@router.get(
    "/{approval_id}",
    response_model=ApprovalResponse,
)
async def get_approval(
    approval_id: UUID,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        return await approval_service.get_approval(
            db=db,
            approval_id=approval_id,
            user_id=user_id,
        )

    except ApprovalNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


# 4. Approve approval
@router.post(
    "/{approval_id}/approve",
    response_model=ApprovalDecisionResponse,
)
async def approve_approval(
    approval_id: UUID,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        approval = await approval_service.approve_approval(
            db=db,
            approval_id=approval_id,
            user_id=user_id,
        )

        return ApprovalDecisionResponse(
            approval_id=approval.id,
            status=approval.status,
            message="Approval granted successfully.",
        )

    except ApprovalNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )

    except ApprovalAlreadyDecidedError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    except ApprovalExpiredError as exc:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail=str(exc),
        )


# 5. Reject approval
@router.post(
    "/{approval_id}/reject",
    response_model=ApprovalDecisionResponse,
)
async def reject_approval(
    approval_id: UUID,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        approval = await approval_service.reject_approval(
            db=db,
            approval_id=approval_id,
            user_id=user_id,
        )

        return ApprovalDecisionResponse(
            approval_id=approval.id,
            status=approval.status,
            message="Approval rejected successfully.",
        )

    except ApprovalNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )

    except ApprovalAlreadyDecidedError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    except ApprovalExpiredError as exc:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail=str(exc),
        )

# 6. Execute approved action

@router.post(
    "/{approval_id}/execute",
    response_model=ApprovalResponse,
    status_code=status.HTTP_200_OK,
)
async def execute_approval(
    approval_id: UUID,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        return await action_execution_service.execute_approval(
            db=db,
            approval_id=approval_id,
            user_id=user_id,
        )

    except ApprovalNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )

    except ApprovalNotApprovedError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    except ApprovalExpiredError as exc:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail=str(exc),
        )        