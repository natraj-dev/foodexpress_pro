from __future__ import annotations

from typing import Iterable

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User, UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def get_current_user(token: str | None = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not token:
        raise credentials_exception

    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise credentials_exception

    user_id = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    user = db.get(User, int(user_id))
    if user is None or not user.is_active:
        raise credentials_exception
    return user


def get_current_active_user(user: User = Depends(get_current_user)) -> User:
    if not user.is_active:
        raise HTTPException(status_code=403, detail="This account has been deactivated.")
    return user


class RoleChecker:
    """Usage: Depends(RoleChecker([UserRole.ADMIN, UserRole.RESTAURANT_OWNER]))"""

    def __init__(self, allowed_roles: Iterable[UserRole]):
        self.allowed_roles = set(allowed_roles)

    def __call__(self, user: User = Depends(get_current_active_user)) -> User:
        if user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.role.value}' is not permitted to perform this action.",
            )
        return user


require_admin = RoleChecker([UserRole.ADMIN])
require_restaurant_owner = RoleChecker([UserRole.RESTAURANT_OWNER, UserRole.ADMIN])
require_delivery_partner = RoleChecker([UserRole.DELIVERY_PARTNER, UserRole.ADMIN])
require_customer = RoleChecker([UserRole.CUSTOMER, UserRole.ADMIN])
require_any_staff = RoleChecker([UserRole.RESTAURANT_OWNER, UserRole.DELIVERY_PARTNER, UserRole.ADMIN])
