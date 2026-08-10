
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.models.audit import AuditCategory
from app.models.user import User, UserRole
from app.db.session import get_db
from app.schemas.user import UserOut
from app.services.audit_service import log_action

router = APIRouter(prefix="/admin/users", tags=["Admin - User Management"])


@router.get("", response_model=List[UserOut])
def list_users(
    role: Optional[UserRole] = None,
    search: Optional[str] = None,
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)
    if search:
        query = query.filter(User.full_name.ilike(
            f"%{search}%") | User.email.ilike(f"%{search}%"))
    return query.order_by(User.created_at.desc()).limit(500).all()


@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    target = db.get(User, user_id)
    if not target:
        raise HTTPException(status_code=404, detail="User not found.")
    return target


@router.patch("/{user_id}/toggle-active", response_model=UserOut)
def toggle_user_active(user_id: int, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    target = db.get(User, user_id)
    if not target:
        raise HTTPException(status_code=404, detail="User not found.")
    if target.id == user.id:
        raise HTTPException(
            status_code=400, detail="You cannot deactivate your own account.")
    target.is_active = not target.is_active
    log_action(
        db, AuditCategory.ADMIN_ACTION, "USER_ACTIVATED" if target.is_active else "USER_DEACTIVATED", user_id=user.id, details=target.email
    )
    db.commit()
    db.refresh(target)
    return target
