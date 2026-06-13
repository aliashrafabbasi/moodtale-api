from datetime import datetime

from pydantic import BaseModel, Field


MAX_MESSAGE_LENGTH = 2000


class CreateChatRequest(BaseModel):
    mood: str = Field(..., min_length=1, max_length=50)


class StartStoryRequest(BaseModel):
    text: str = Field(default="", max_length=MAX_MESSAGE_LENGTH)
    mood: str | None = Field(default=None, min_length=1, max_length=50)


class SendMessageRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=MAX_MESSAGE_LENGTH)
    mood: str | None = Field(default=None, min_length=1, max_length=50)


class MessageItem(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatItem(BaseModel):
    id: int
    title: str
    mood: str | None
    created_at: datetime
    message_count: int = 0
    last_message_preview: str | None = None
    has_story: bool = False


class ChatMeta(BaseModel):
    id: int
    title: str
    mood: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class CreateChatResponse(BaseModel):
    success: bool = True
    message: str
    chat: ChatMeta


class ChatListResponse(BaseModel):
    success: bool = True
    total: int
    chats: list[ChatItem]


class ChatDetailResponse(BaseModel):
    success: bool = True
    chat: ChatMeta
    message_count: int
    messages: list[MessageItem]


class StoryActionResponse(BaseModel):
    success: bool = True
    chat_id: int
    mood: str
    story: str
    user_message: MessageItem
    ai_message: MessageItem


class DeleteChatResponse(BaseModel):
    success: bool = True
    message: str
    chat_id: int


class MoodItem(BaseModel):
    id: str
    label: str


class MoodsResponse(BaseModel):
    success: bool = True
    total: int
    moods: list[MoodItem]
