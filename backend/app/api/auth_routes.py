"""TripWise AI — Auth & User Management API Routes (/v1/auth, /v1/users)."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user
from app.models.models import User
from app.schemas.schemas import (
    GoogleSignInRequest,
    RefreshTokenRequest,
    TokenResponse,
    UserCreate,
    UserLogin,
    UserOut,
    UserProfileUpdate,
)
from app.services.auth_service import AuthService

auth_router = APIRouter(prefix="/v1", tags=["auth"])


@auth_router.post("/auth/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    return await AuthService(db).register(payload)


@auth_router.post("/auth/login", response_model=TokenResponse)
async def login(payload: UserLogin, db: AsyncSession = Depends(get_db)):
    return await AuthService(db).login(payload)


@auth_router.post("/auth/google", response_model=TokenResponse)
async def google_sign_in(payload: GoogleSignInRequest, db: AsyncSession = Depends(get_db)):
    return await AuthService(db).google_sign_in(payload.id_token)


@auth_router.post("/auth/refresh", response_model=TokenResponse)
async def refresh_tokens(payload: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    return await AuthService(db).refresh(payload.refresh_token)


@auth_router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    payload: Optional[RefreshTokenRequest] = None,
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    await AuthService(db).logout(
        payload.refresh_token if payload else None,
        user=user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@auth_router.get("/users/me", response_model=UserOut)
async def get_me(user: User = Depends(get_current_user)):
    return user


@auth_router.patch("/users/me", response_model=UserOut)
async def update_me(
    payload: UserProfileUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await AuthService(db).update_profile(user, payload)


@auth_router.delete("/users/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_me(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await AuthService(db).delete_account(user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
