from sqlalchemy.orm import Session
from fastapi import HTTPException

from models.chat import Chat
from models.message import Message
from models.user import User
from services.chat_ai import generate_story_start, generate_story_continue

PREVIEW_LENGTH = 120


def _get_username(db: Session, email: str) -> str:
    user = db.query(User).filter(User.email == email).first()
    return user.username if user else ""


def _get_owned_chat(db: Session, chat_id: int, user_email: str) -> Chat:
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    if chat.user_email != user_email:
        raise HTTPException(status_code=403, detail="Not your chat")
    return chat


def _preview(text: str | None) -> str | None:
    if not text:
        return None
    if len(text) <= PREVIEW_LENGTH:
        return text
    return text[:PREVIEW_LENGTH].rstrip() + "…"


def _chat_item(db: Session, chat: Chat) -> dict:
    messages = (
        db.query(Message)
        .filter(Message.chat_id == chat.id)
        .order_by(Message.created_at.desc())
        .all()
    )
    count = len(messages)
    last = messages[0] if messages else None
    return {
        "id": chat.id,
        "title": chat.title,
        "mood": chat.mood,
        "created_at": chat.created_at,
        "message_count": count,
        "last_message_preview": _preview(last.content if last else None),
        "has_story": count > 0,
    }


def create_chat(db: Session, user_email: str, mood: str):
    chat = Chat(user_email=user_email, mood=mood, title=f"{mood.title()} Story")
    db.add(chat)
    db.commit()
    db.refresh(chat)
    return {
        "success": True,
        "message": "Chat created successfully",
        "chat": chat,
    }


def get_user_chats(db: Session, user_email: str):
    chats = (
        db.query(Chat)
        .filter(Chat.user_email == user_email)
        .order_by(Chat.created_at.desc())
        .all()
    )
    items = [_chat_item(db, chat) for chat in chats]
    return {
        "success": True,
        "total": len(items),
        "chats": items,
    }


def get_chat_detail(db: Session, chat_id: int, user_email: str):
    chat = _get_owned_chat(db, chat_id, user_email)
    messages = (
        db.query(Message)
        .filter(Message.chat_id == chat_id)
        .order_by(Message.created_at.asc())
        .all()
    )
    return {
        "success": True,
        "chat": chat,
        "message_count": len(messages),
        "messages": messages,
    }


def delete_chat(db: Session, chat_id: int, user_email: str):
    _get_owned_chat(db, chat_id, user_email)
    db.query(Message).filter(Message.chat_id == chat_id).delete()
    db.query(Chat).filter(Chat.id == chat_id).delete()
    db.commit()
    return {
        "success": True,
        "message": "Chat deleted successfully",
        "chat_id": chat_id,
    }


def _apply_mood(chat: Chat, mood: str | None) -> str:
    if mood and mood.strip():
        chat.mood = mood.strip()
        chat.title = f"{chat.mood.title()} Story"
    return chat.mood or "happy"


def start_story(
    db: Session,
    chat_id: int,
    user_email: str,
    user_message: str = "",
    mood: str | None = None,
):
    chat = _get_owned_chat(db, chat_id, user_email)
    username = _get_username(db, user_email)

    mood = _apply_mood(chat, mood)
    db.commit()
    db.refresh(chat)
    seed = user_message.strip() or mood
    story = generate_story_start(mood, seed, username)

    user_msg = Message(chat_id=chat_id, role="user", content=seed)
    ai_msg = Message(chat_id=chat_id, role="ai", content=story)

    db.add_all([user_msg, ai_msg])
    db.commit()
    db.refresh(user_msg)
    db.refresh(ai_msg)

    return {
        "success": True,
        "chat_id": chat_id,
        "mood": mood,
        "story": story,
        "user_message": user_msg,
        "ai_message": ai_msg,
    }


def continue_story(
    db: Session,
    chat_id: int,
    user_text: str,
    user_email: str,
    mood: str | None = None,
):
    chat = _get_owned_chat(db, chat_id, user_email)

    messages = (
        db.query(Message)
        .filter(Message.chat_id == chat_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    history = "\n".join([f"{m.role}: {m.content}" for m in messages])
    username = _get_username(db, user_email)
    mood = _apply_mood(chat, mood)
    db.commit()
    db.refresh(chat)

    story = generate_story_continue(mood, history, user_text, username)

    user_msg = Message(chat_id=chat_id, role="user", content=user_text)
    ai_msg = Message(chat_id=chat_id, role="ai", content=story)

    db.add_all([user_msg, ai_msg])
    db.commit()
    db.refresh(user_msg)
    db.refresh(ai_msg)

    return {
        "success": True,
        "chat_id": chat_id,
        "mood": mood,
        "story": story,
        "user_message": user_msg,
        "ai_message": ai_msg,
    }
