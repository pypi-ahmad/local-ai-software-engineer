from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any, cast

from jose import JWTError, jwt  # type: ignore[import-untyped]
from passlib.context import CryptContext  # type: ignore[import-untyped]

from local_ai_se.core.config import settings

_pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def hash_password(password: str) -> str:
    return cast(str, _pwd_context.hash(password))


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return cast(bool, _pwd_context.verify(plain_password, hashed_password))


def create_access_token(subject: str, expires_minutes: int | None = None) -> str:
    ttl = expires_minutes or settings.jwt_access_expire_minutes
    expires_at = datetime.now(UTC) + timedelta(minutes=ttl)
    payload: dict[str, Any] = {"sub": subject, "exp": expires_at}
    return cast(str, jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm))


def decode_access_token(token: str) -> dict[str, Any] | None:
    try:
        decoded = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return cast(dict[str, Any], decoded)
    except JWTError:
        return None
