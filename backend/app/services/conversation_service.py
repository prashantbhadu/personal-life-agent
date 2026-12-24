
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.repositories.conversation_repository import (
    conversation_repository,
)
from backend.app.schemas.conversation import ConversationCreate


class ConversationNotFoundError(Exception):
    pass


class ConversationService:

    def __init__(self):
        self.repository = conversation_repository

    async def create_conversation(
        self,
        db: AsyncSession,
        user_id: UUID,
        conversation_data: ConversationCreate,
    ):
        try:
            conversation = await self.repository.create(
                db=db,
                user_id=user_id,
                title=conversation_data.title,
            )

            await db.commit()
            await db.refresh(conversation)

            return conversation

        except Exception:
            await db.rollback()
            raise

    async def get_conversation(
        self,
        db: AsyncSession,
        conversation_id: UUID,
        user_id: UUID,
    ):
        conversation = await self.repository.get_by_id(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
        )

        if conversation is None:
            raise ConversationNotFoundError("Conversation not found")

        return conversation

    async def get_all_conversations(
        self,
        db: AsyncSession,
        user_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ):
        return await self.repository.get_all(
            db=db,
            user_id=user_id,
            skip=skip,
            limit=limit,
        )

    async def update_conversation_title(
        self,
        db: AsyncSession,
        conversation_id: UUID,
        user_id: UUID,
        title: str,
    ):
        conversation = await self.get_conversation(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
        )

        try:
            updated_conversation = await self.repository.update_title(
                db=db,
                conversation=conversation,
                title=title,
            )

            await db.commit()
            await db.refresh(updated_conversation)

            return updated_conversation

        except Exception:
            await db.rollback()
            raise

    async def delete_conversation(
        self,
        db: AsyncSession,
        conversation_id: UUID,
        user_id: UUID,
    ):
        conversation = await self.get_conversation(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
        )

        try:
            await self.repository.delete(
                db=db,
                conversation=conversation,
            )

            await db.commit()

        except Exception:
            await db.rollback()
            raise


conversation_service = ConversationService()
