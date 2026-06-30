from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.core.security import create_access_token, hash_password, verify_password
from local_ai_se.db.models import User
from local_ai_se.db.session import get_db_session
from local_ai_se.schemas.auth import LoginRequest, TokenResponse

router = APIRouter()


@router.post("/bootstrap", response_model=TokenResponse)
async def bootstrap_admin(payload: LoginRequest, session: AsyncSession = Depends(get_db_session)) -> TokenResponse:
    existing = (await session.execute(select(User).where(User.email == payload.email))).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User exists")

    user = User(email=payload.email, hashed_password=hash_password(payload.password), role="admin")
    session.add(user)
    await session.commit()
    return TokenResponse(access_token=create_access_token(subject=user.email))


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, session: AsyncSession = Depends(get_db_session)) -> TokenResponse:
    user = (await session.execute(select(User).where(User.email == payload.email))).scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return TokenResponse(access_token=create_access_token(subject=user.email))
