from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.conversations import Message


class MessageRepository:

    async def create(
        self,
        db: AsyncSession,
        conversation_id: UUID,
        role: str,
        content: str,
        extra_data: dict | None = None,
    ) -> Message:

        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            extra_data=extra_data or {},
        )

        db.add(message)
        await db.flush()

        return message

    async def get_by_id(
        self,
        db: AsyncSession,
        message_id: UUID,
        conversation_id: UUID,
    ) -> Message | None:

        query = select(Message).where(
            Message.id == message_id,
            Message.conversation_id == conversation_id,
        )

        result = await db.execute(query)

        return result.scalar_one_or_none()

    async def get_all(
        self,
        db: AsyncSession,
        conversation_id: UUID,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Message]:

        query = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(
                Message.created_at.asc(),
                Message.id.asc(),
            )
            .offset(skip)
            .limit(limit)
        )

        result = await db.execute(query)

        return list(result.scalars().all())


message_repository = MessageRepository()