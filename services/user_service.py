from sqlalchemy.orm import Session
from fastapi import HTTPException

from models.user import User
from schemas.auth import UserPublic


def get_user_by_email(db: Session, email: str) -> User:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def to_user_public(user: User) -> UserPublic:
    return UserPublic(id=user.id, username=user.username, email=user.email)
