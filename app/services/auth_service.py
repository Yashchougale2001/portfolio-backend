"""Authentication service — login, token generation."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import LoginRequest, TokenResponse
from app.utils.security import create_access_token, verify_password
from app.config import settings


async def authenticate_user(
    db: AsyncSession, credentials: LoginRequest
) -> TokenResponse | None:
    """Validate credentials and return JWT if valid."""
    stmt = select(User).where(User.email == credentials.email, User.is_active == True)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None or not verify_password(credentials.password, user.hashed_password):
        return None

    token = create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "username": user.username,
            "is_admin": user.is_admin,
        }
    )

    return TokenResponse(
        access_token=token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )