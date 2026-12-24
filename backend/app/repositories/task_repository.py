from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.models.task import Task

class TaskRepository:
    async def create(
        self,
        db: AsyncSession,
        user_id: UUID,
        task_data: dict
    )-> Task:
        task=Task(
            user_id = user_id,
            **task_data
        )

        db.add(task)
        await db.flush()
        return task

    async def get_by_id(
        self,
        db: AsyncSession,
        task_id: UUID,
        user_id: UUID
    ) -> Task | None:

        query = select(Task).where(
            Task.id == task_id,
            Task.user_id == user_id
        )

        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def get_all(
        self,
        db: AsyncSession,
        user_id: UUID,
        skip: int = 0,
        limit: int =20
    ) -> list[Task]:
        query = (
            select(Task)
            .where(Task.user_id == user_id)
            .order_by(Task.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        result = await db.execute(query)

        return list(result.scalars().all())

    async def update(
        self,
        db: AsyncSession,
        task: Task,
        update_data: dict
    ) -> Task:
        for field, value in update_data.items():
            setattr(task, field, value)

        await db.flush()
        return task
    async def delete(
        self,
        db: AsyncSession,
        task: Task
    ) -> None:
        await db.delete(task)
        await db.flush()

task_repository = TaskRepository()               