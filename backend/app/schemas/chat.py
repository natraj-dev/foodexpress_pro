from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.chat import ChatThreadType


class MessageCreate(BaseModel):
    thread_type: ChatThreadType
    order_id: Optional[int] = None
    receiver_id: Optional[int] = None
    content: Optional[str] = None
    image_url: Optional[str] = None


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    thread_type: ChatThreadType
    order_id: Optional[int] = None
    sender_id: int
    receiver_id: Optional[int] = None
    content: Optional[str] = None
    image_url: Optional[str] = None
    is_ai_generated: bool
    is_read: bool
    created_at: datetime
