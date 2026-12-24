
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.repositories.message_repository import (
    message_repository,
)
from backend.app.repositories.conversation_repository import (
    conversation_repository,
)
from backend.app.services.conversation_service import (
    conversation_service,
)
from backend.app.services.conversation_service import (
    ConversationNotFoundError,
)


class MessageService:

    def __init__(self):
        self.message_repository = message_repository
        self.conversation_repository = conversation_repository
        self.conversation_service = conversation_service

    async def create_message(
        self,
        db: AsyncSession,
        conversation_id: UUID,
        user_id: UUID,
        role: str,
        content: str,
        extra_data: dict | None = None,
    ):
        # Verify conversation ownership
        conversation = await self.conversation_service.get_conversation(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
        )

        # Validate role
        if role not in ("user", "assistant"):
            raise ValueError("Invalid message role")

        try:
            # Save message
            message = await self.message_repository.create(
                db=db,
                conversation_id=conversation_id,
                role=role,
                content=content,
                extra_data=extra_data,
            )
            await db.refresh(message, attribute_names=["created_at"])
            # Update conversation timestamp
            conversation.updated_at = message.created_at

            await db.commit()
            await db.refresh(message)

            return message

        except Exception:
            await db.rollback()
            raise

    async def get_messages(
        self,
        db: AsyncSession,
        conversation_id: UUID,
        user_id: UUID,
        skip: int = 0,
        limit: int = 50,
    ):
        # Verify conversation ownership
        await self.conversation_service.get_conversation(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
        )

        return await self.message_repository.get_all(
            db=db,
            conversation_id=conversation_id,
            skip=skip,
            limit=limit,
        )


message_service = MessageService()
