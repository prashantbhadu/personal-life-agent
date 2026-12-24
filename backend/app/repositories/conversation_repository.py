from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.conversations import Conversation


class ConversationRepository:

    async def create(
        self,
        db: AsyncSession,
        user_id: UUID,
        title: str | None = None,
    ) -> Conversation:

        conversation = Conversation(
            user_id=user_id,
            title=title,
        )

        db.add(conversation)
        await db.flush()

        return conversation

    async def get_by_id(
        self,
        db: AsyncSession,
        conversation_id: UUID,
        user_id: UUID,
    ) -> Conversation | None:

        query = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
        )

        result = await db.execute(query)

        return result.scalar_one_or_none()

    async def get_all(
        self,
        db: AsyncSession,
        user_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Conversation]:

        query = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )

        result = await db.execute(query)

        return list(result.scalars().all())

    async def update_title(
        self,
        db: AsyncSession,
        conversation: Conversation,
        title: str,
    ) -> Conversation:

        conversation.title = title

        await db.flush()

        return conversation

    async def delete(
        self,
        db: AsyncSession,
        conversation: Conversation,
    ) -> None:

        await db.delete(conversation)
        await db.flush()


conversation_repository = ConversationRepository()