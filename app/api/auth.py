# app/api/auth.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
)
from app.models.user import User
from app.schemas.user import UserSignup, UserLogin, TokenResponse, UserResponse
from app.api.deps import get_current_user # <-- Import karo

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

# ... (Signup aur Login same rahenge)

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Get current logged-in user details"""
    return current_user