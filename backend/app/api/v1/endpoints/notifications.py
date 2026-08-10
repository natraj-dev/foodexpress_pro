
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, require_admin
from app.models.notification import Notification, NotificationType
from app.models.user import User, UserRole
from app.db.session import get_db
from app.schemas.notification import BroadcastNotificationRequest, NotificationOut

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=List[NotificationOut])
def list_notifications(unread_only: bool = False, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    query = db.query(Notification).filter(Notification.user_id == user.id)
    if unread_only:
        query = query.filter(Notification.is_read == False)  # noqa: E712
    return query.order_by(Notification.created_at.desc()).limit(100).all()


@router.patch("/{notification_id}/read", response_model=NotificationOut)
def mark_read(notification_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    notification = db.query(Notification).filter(
        Notification.id == notification_id, Notification.user_id == user.id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found.")
    notification.is_read = True
    db.commit()
    db.refresh(notification)
    return notification


@router.patch("/read-all")
def mark_all_read(user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db.query(Notification).filter(Notification.user_id == user.id, Notification.is_read == False).update(  # noqa: E712
        {"is_read": True}
    )
    db.commit()
    return {"message": "All notifications marked as read."}


@router.post("/broadcast", status_code=201)
def broadcast_notification(payload: BroadcastNotificationRequest, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 16: Promotional Notifications, sent platform-wide or to a specific role."""
    query = db.query(User).filter(User.is_active == True)  # noqa: E712
    if payload.target_role:
        query = query.filter(User.role == payload.target_role)
    users = query.all()
    for u in users:
        db.add(
            Notification(
                user_id=u.id,
                type=NotificationType.PROMOTIONAL,
                title=payload.title,
                body=payload.body,
            )
        )
    db.commit()
    return {"message": f"Notification sent to {len(users)} users."}
