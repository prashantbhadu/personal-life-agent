from uuid import UUID
from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.database.session import get_db
from backend.app.schemas.task import TaskCreate, TaskResponse, TaskUpdate
from backend.app.services.task_service import(
    task_service,
    TaskNotFoundError,
)

router = APIRouter()

#Temporary development-only user identification

async def get_dev_user_id(
    user_id: UUID = Header(alias = "X-User_ID"),
) -> UUID:
    return user_id

@router.post(
    "",
    response_model = TaskResponse,
    status_code= status.HTTP_201_CREATED,
)    

async def create_task(
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    return await task_service.create_task(
        db=db,
        user_id = user_id,
        task_data = task_data,
    )

@router.get("", response_model= list[TaskResponse])
async def get_all_tasks(
    skip: int = Query(default=0, ge=0),
    limit: int=Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    return await task_service.get_all_tasks(
        db=db,
        user_id=user_id,
        skip=skip,
        limit=limit,
    )

@router.get("/{task_id}", response_model= TaskResponse)

async def get_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try: 
        return await task_service.get_task(
            db=db,
            task_id = task_id,
            user_id = user_id,
        )

    except TaskNotFoundError:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

@router.patch("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(
    task_id: UUID,
    db: AsyncSession  = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        return await task_service.complete_task(
            db=db,
            task_id=task_id,
            user_id=user_id,
        )
    except TaskNotFoundError:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Task not found"
        )


@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        return await task_service.update_task(
            db=db,
            task_id=task_id,
            user_id=user_id,
            update_data=task_data,
        )

    except TaskNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )



@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        await task_service.delete_task(
            db=db,
            task_id=task_id,
            user_id=user_id,
        )
    except TaskNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

