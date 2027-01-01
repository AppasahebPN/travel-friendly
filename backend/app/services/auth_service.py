"""TripWise AI — Authentication & User Management Service."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_token,
    verify_google_id_token,
    verify_password,
)
from app.models.models import User
from app.repositories.user_repository import UserRepository
from app.schemas.schemas import TokenResponse, UserCreate, UserLogin, UserProfileUpdate


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.users = UserRepository(db)

    async def _issue_token_pair(self, user: User) -> TokenResponse:
        access_token, expires_in = create_access_token(user.id, user.email)
        raw_refresh, jti, expires_at = create_refresh_token()
        await self.users.store_refresh_token(
            user_id=user.id,
            token_hash=hash_token(raw_refresh),
            jti=jti,
            expires_at=expires_at,
        )
        return TokenResponse(
            access_token=access_token,
            refresh_token=raw_refresh,
            expires_in=expires_in,
            user_id=user.id,
            email=user.email,
            display_name=user.display_name,
        )

    async def register(self, payload: UserCreate) -> TokenResponse:
        existing = await self.users.get_by_email(payload.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists.",
            )
        user = await self.users.create_user(
            email=payload.email,
            hashed_password=hash_password(payload.password),
            display_name=payload.display_name,
        )
        return await self._issue_token_pair(user)

    async def login(self, payload: UserLogin) -> TokenResponse:
        user = await self.users.get_by_email(payload.email)
        if not user or not user.is_active or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )
        return await self._issue_token_pair(user)

    async def google_sign_in(self, id_token: str) -> TokenResponse:
        info = await verify_google_id_token(id_token)
        user = await self.users.get_by_google_sub(info["sub"])
        if user is None:
            user = await self.users.get_by_email(info["email"])
            if user is not None:
                user.google_sub = info["sub"]
                await self.db.flush()
            else:
                import secrets
                user = await self.users.create_user(
                    email=info["email"],
                    hashed_password=hash_password(secrets.token_urlsafe(32)),
                    display_name=info["name"],
                    google_sub=info["sub"],
                )
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated.")
        return await self._issue_token_pair(user)

    async def refresh(self, raw_refresh_token: str) -> TokenResponse:
        token_hash = hash_token(raw_refresh_token)
        stored = await self.users.get_refresh_token_by_hash(token_hash)
        if stored is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token.",
            )
        now = datetime.now(timezone.utc)
        expires = stored.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        if stored.revoked_at is not None:
            # Refresh token reuse detected — persist revocation of all user tokens before returning 401
            await self.users.revoke_all_user_tokens(stored.user_id)
            await self.db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has been revoked.",
            )
        if expires <= now:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has expired.",
            )

        user = await self.users.get_by_id(stored.user_id)
        if user is None or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is unavailable.",
            )

        # Rotate refresh token atomically
        access_token, expires_in = create_access_token(user.id, user.email)
        new_raw, new_jti, new_exp = create_refresh_token()
        await self.users.revoke_refresh_token(stored, replaced_by_jti=new_jti)
        await self.users.store_refresh_token(
            user_id=user.id,
            token_hash=hash_token(new_raw),
            jti=new_jti,
            expires_at=new_exp,
        )
        return TokenResponse(
            access_token=access_token,
            refresh_token=new_raw,
            expires_in=expires_in,
            user_id=user.id,
            email=user.email,
            display_name=user.display_name,
        )

    async def logout(self, raw_refresh_token: Optional[str], user: Optional[User] = None) -> None:
        if raw_refresh_token:
            stored = await self.users.get_refresh_token_by_hash(hash_token(raw_refresh_token))
            if stored:
                await self.users.revoke_refresh_token(stored)
        elif user:
            await self.users.revoke_all_user_tokens(user.id)

    async def update_profile(self, user: User, payload: UserProfileUpdate) -> User:
        return await self.users.update_profile(
            user,
            display_name=payload.display_name,
            preferred_language=payload.preferred_language,
            home_city=payload.home_city,
            preferred_budget_basis=payload.preferred_budget_basis,
            preferred_pace=payload.preferred_pace,
            preferred_interests=payload.preferred_interests,
        )

    async def delete_account(self, user: User) -> None:
        await self.users.delete_user(user)
