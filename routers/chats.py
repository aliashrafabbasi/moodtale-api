from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.database import get_db
from core.security import get_current_user
from schemas.chat import (
    CreateChatRequest,
    StartStoryRequest,
    SendMessageRequest,
    CreateChatResponse,
    ChatListResponse,
    ChatDetailResponse,
    StoryActionResponse,
    DeleteChatResponse,
)
from services.chat_service import (
    create_chat,
    get_user_chats,
    start_story,
    continue_story,
    get_chat_detail,
    delete_chat,
)

router = APIRouter(prefix="/chats", tags=["Chats"])


@router.get("", response_model=ChatListResponse)
def list_chats(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return get_user_chats(db, user)


@router.post("", response_model=CreateChatResponse, status_code=201)
def create_chat_endpoint(
    body: CreateChatRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    return create_chat(db, user, body.mood)


@router.get("/{chat_id}", response_model=ChatDetailResponse)
def get_chat(
    chat_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    return get_chat_detail(db, chat_id, user)


@router.delete("/{chat_id}", response_model=DeleteChatResponse)
def remove_chat(
    chat_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    return delete_chat(db, chat_id, user)


@router.post("/{chat_id}/start", response_model=StoryActionResponse)
def start_story_endpoint(
    chat_id: int,
    body: StartStoryRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    return start_story(db, chat_id, user, body.text, body.mood)


@router.post("/{chat_id}/messages", response_model=StoryActionResponse)
def send_message(
    chat_id: int,
    body: SendMessageRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    return continue_story(db, chat_id, body.text, user, body.mood)
