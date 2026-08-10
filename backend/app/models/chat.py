
from __future__ import annotations

import enum
from typing import Optional

from sqlalchemy import Boolean, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class ChatThreadType(str, enum.Enum):
    CUSTOMER_RESTAURANT = "CUSTOMER_RESTAURANT"
    CUSTOMER_DELIVERY = "CUSTOMER_DELIVERY"
    CUSTOMER_SUPPORT = "CUSTOMER_SUPPORT"


class Message(Base, TimestampMixin):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    thread_type: Mapped[ChatThreadType] = mapped_column(
        Enum(ChatThreadType), nullable=False)
    order_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("orders.id"), nullable=True, index=True)

    sender_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False)
    receiver_id: Mapped[Optional[int]] = mapped_column(ForeignKey(
        "users.id"), nullable=True)  # null for support (AI) thread

    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True)
    is_ai_generated: Mapped[bool] = mapped_column(
        Boolean, default=False)  # AI Support Chatbot replies
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)

    sender: Mapped["User"] = relationship(foreign_keys=[sender_id])
