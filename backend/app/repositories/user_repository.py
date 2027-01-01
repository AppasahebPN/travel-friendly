"""TripWise AI — User & Refresh Token Repository."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import RefreshToken, User


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: int) -> Optional[User]:
        stmt = select(User).where(User.id == user_id)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        stmt = select(User).where(User.email == email.strip().lower())
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_by_google_sub(self, google_sub: str) -> Optional[User]:
        stmt = select(User).where(User.google_sub == google_sub)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def create_user(
        self,
        *,
        email: str,
        hashed_password: str,
        display_name: str = "Traveler",
        home_city: Optional[str] = None,
        google_sub: Optional[str] = None,
    ) -> User:
        user = User(
            email=email.strip().lower(),
            hashed_password=hashed_password,
            display_name=display_name.strip() or "Traveler",
            home_city=home_city,
            google_sub=google_sub,
        )
        self.db.add(user)
        await self.db.flush()
        return user

    async def update_profile(
        self,
        user: User,
        *,
        display_name: Optional[str] = None,
        preferred_language: Optional[str] = None,
        home_city: Optional[str] = None,
        preferred_budget_basis: Optional[str] = None,
        preferred_pace: Optional[str] = None,
        preferred_interests: Optional[list] = None,
    ) -> User:
        if display_name is not None:
            user.display_name = display_name.strip() or user.display_name
        if preferred_language is not None:
            user.preferred_language = preferred_language.strip()
        if home_city is not None:
            user.home_city = home_city.strip() or None
        if preferred_budget_basis is not None:
            user.preferred_budget_basis = preferred_budget_basis
        if preferred_pace is not None:
            user.preferred_pace = preferred_pace
        if preferred_interests is not None:
            user.preferred_interests = preferred_interests
        await self.db.flush()
        return user

    async def delete_user(self, user: User) -> None:
        await self.db.delete(user)
        await self.db.flush()

    # ── Refresh Token Rotation & Revocation ──────────────────────────

    async def store_refresh_token(
        self,
        *,
        user_id: int,
        token_hash: str,
        jti: str,
        expires_at: datetime,
    ) -> RefreshToken:
        rt = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            jti=jti,
            expires_at=expires_at,
        )
        self.db.add(rt)
        await self.db.flush()
        return rt

    async def get_refresh_token_by_hash(self, token_hash: str) -> Optional[RefreshToken]:
        stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def revoke_refresh_token(
        self,
        token: RefreshToken,
        replaced_by_jti: Optional[str] = None,
    ) -> None:
        token.revoked_at = datetime.now(timezone.utc)
        if replaced_by_jti:
            token.replaced_by_jti = replaced_by_jti
        await self.db.flush()

    async def revoke_all_user_tokens(self, user_id: int) -> None:
        stmt = (
            update(RefreshToken)
            .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=datetime.now(timezone.utc))
        )
        await self.db.execute(stmt)
        await self.db.flush()
