
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_token(subject: str, extra_claims: Optional[dict] = None, expires_delta: Optional[timedelta] = None,
                 token_type: str = "access") -> str:
    if expires_delta is None:
        if token_type == "access":
            expires_delta = timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        else:
            expires_delta = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    expire = datetime.now(timezone.utc) + expires_delta
    to_encode: dict[str, Any] = {"sub": str(
        subject), "exp": expire, "type": token_type}
    if extra_claims:
        to_encode.update(extra_claims)
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(user_id: int, role: str) -> str:
    return create_token(subject=user_id, extra_claims={"role": role}, token_type="access")


def create_refresh_token(user_id: int) -> str:
    return create_token(subject=user_id, token_type="refresh")


def create_special_token(user_id: int, purpose: str, minutes: int = 30) -> str:
    """Used for email verification / password reset single-purpose tokens."""
    return create_token(
        subject=user_id,
        extra_claims={"purpose": purpose},
        expires_delta=timedelta(minutes=minutes),
        token_type="special",
    )


def decode_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None
