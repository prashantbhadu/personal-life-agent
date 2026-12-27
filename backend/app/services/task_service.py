from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.repositories.task_repository import task_repository
from backend.app.schemas.task import TaskCreate, TaskUpdate
from backend.app.schemas.common import TaskStatus

class TaskNotFoundError(Exception):
    pass

class TaskService:
    
    def __init__(self):
        self.repository = task_repository

    async def create_task(
        self,
        db: AsyncSession,
        user_id: UUID,
        task_data: TaskCreate,
        *,
        auto_commit: bool = True,
    ):

        data = task_data.model_dump()

        try:
            task = await self.repository.create(
                db=db,
                user_id=user_id,
                task_data=data,
            )

            if auto_commit:
                await db.commit()
            else:
                await db.flush()

            await db.refresh(task)

            return task

        except Exception:
            if auto_commit:
                await db.rollback()

            raise


    async def get_task(
        self,
        db: AsyncSession,
        task_id: UUID,
        user_id: UUID
    ):
      task = await self.repository.get_by_id(
        db=db,
        task_id = task_id,
        user_id = user_id
      )

      if task is None:
        raise TaskNotFoundError("Task not found")
      return task

    async def get_all_tasks(
        self,
        db: AsyncSession,
        user_id: UUID,
        skip: int = 0,
        limit: int = 20
    ):
        return await self.repository.get_all(
            db=db,
            user_id = user_id,
            skip=skip,
            limit=limit
        )
    async def update_task(
        self,
        db: AsyncSession,
        task_id: UUID,
        user_id: UUID,
        update_data: TaskUpdate,
        *,
        auto_commit: bool = True,
    ):

        task = await self.get_task(
            db=db,
            task_id=task_id,
            user_id=user_id,
        )

        data = update_data.model_dump(
            exclude_unset=True
        )

        if not data:
            return task

        try:
            updated_task = await self.repository.update(
                db=db,
                task=task,
                update_data=data,
            )

            if auto_commit:
                await db.commit()
            else:
                await db.flush()

            await db.refresh(updated_task)

            return updated_task

        except Exception:
            if auto_commit:
                await db.rollback()

            raise   
        
                
    async def complete_task(
        self,
        db: AsyncSession,
        task_id: UUID,
        user_id: UUID
    ):
        task = await self.get_task(
            db=db,
            task_id = task_id,
            user_id = user_id
        )

        if task.status == TaskStatus.COMPLETED:
            return task

        try:
            updated_task = await self.repository.update(
                db=db,
                task=task,
                update_data={
                    "status": TaskStatus.COMPLETED
                }
            )

            await db.commit()
            await db.refresh(updated_task)

            return updated_task

        except Exception:
            await db.rollback()
            raise

    async def delete_task(
        self,
        db: AsyncSession,
        task_id: UUID,
        user_id: UUID
    ):
        task = await self.get_task(
                db=db,
                task_id=task_id,
                user_id = user_id

            )
        try:
            await self.repository.delete(
            db=db,
            task=task
        )

            await db.commit()
        except Exception:
            await db.rollback()
            raise

task_service = TaskService()          

