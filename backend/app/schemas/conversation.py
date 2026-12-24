from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

# create a new conversation

class ConversationCreate(BaseModel):
    title: str | None = Field(
        default = None,
        max_length=200
    )

    # Return conversation details
class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str|None
    created_at: datetime
    updated_at: datetime    

# save a user message
class MessageCreate(BaseModel):
    content: str = Field(
        min_length=1,
        max_length=10000
    )    

# return a stored message
class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    conversation_id: UUID
    role: str
    content: str
    extra_data: dict
    created_at: datetime    