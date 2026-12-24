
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

from backend.app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    MessageCreate,
    MessageResponse,
)

from backend.app.services.conversation_service import (
    conversation_service,
    ConversationNotFoundError,
)

from backend.app.services.message_service import message_service


router = APIRouter()


# Temporary development-only user identification.
# Replace with real authentication later.
async def get_dev_user_id(
    user_id: UUID = Header(alias="X-User-ID"),
) -> UUID:
    return user_id


# 1. Create a conversation
@router.post(
    "",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_conversation(
    conversation_data: ConversationCreate,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    return await conversation_service.create_conversation(
        db=db,
        user_id=user_id,
        conversation_data=conversation_data,
    )


# 2. Get all conversations
@router.get(
    "",
    response_model=list[ConversationResponse],
)
async def get_all_conversations(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    return await conversation_service.get_all_conversations(
        db=db,
        user_id=user_id,
        skip=skip,
        limit=limit,
    )


# 3. Get one conversation
@router.get(
    "/{conversation_id}",
    response_model=ConversationResponse,
)
async def get_conversation(
    conversation_id: UUID,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        return await conversation_service.get_conversation(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
        )

    except ConversationNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )


# 4. Get messages of a conversation
@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse],
)
async def get_messages(
    conversation_id: UUID,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        return await message_service.get_messages(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
            skip=skip,
            limit=limit,
        )

    except ConversationNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )


# 5. Save a user message
@router.post(
    "/{conversation_id}/messages",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_message(
    conversation_id: UUID,
    message_data: MessageCreate,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        return await message_service.create_message(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
            role="user",
            content=message_data.content,
        )

    except ConversationNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )


# 6. Delete a conversation
@router.delete(
    "/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_conversation(
    conversation_id: UUID,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_dev_user_id),
):
    try:
        await conversation_service.delete_conversation(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
        )

    except ConversationNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )
