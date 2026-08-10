from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.notification import NotificationType


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: NotificationType
    title: str
    body: str
    related_order_id: Optional[int] = None
    is_read: bool
    created_at: datetime


class BroadcastNotificationRequest(BaseModel):
    """MODULE 16: Promotional Notifications, sent by ADMIN to a target role or everyone."""
    title: str
    body: str
    target_role: Optional[str] = None  # None = all users
