from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.database import get_db
from core.security import get_current_user
from schemas.auth import (
    SignupRequest,
    LoginRequest,
    SignupResponse,
    LoginResponse,
    MeResponse,
)
from services.auth_service import create_user, authenticate_user
from services.user_service import get_user_by_email, to_user_public

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/signup", response_model=SignupResponse, status_code=201)
def signup(body: SignupRequest, db: Session = Depends(get_db)):
    return create_user(db, body.username, body.email, body.password)


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    return authenticate_user(db, body.email, body.password)


@router.get("/me", response_model=MeResponse)
def me(email: str = Depends(get_current_user), db: Session = Depends(get_db)):
    user = get_user_by_email(db, email)
    return {"success": True, "user": to_user_public(user)}
