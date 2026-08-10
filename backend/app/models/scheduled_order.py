
from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class RecurrenceType(str, enum.Enum):
    NONE = "NONE"
    DAILY = "DAILY"
    WEEKLY = "WEEKLY"


class ScheduledOrderStatus(str, enum.Enum):
    SCHEDULED = "SCHEDULED"
    PROCESSING = "PROCESSING"
    PLACED = "PLACED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class ScheduledOrder(Base, TimestampMixin):
    __tablename__ = "scheduled_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), nullable=False, index=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False)
    delivery_address_id: Mapped[int] = mapped_column(
        ForeignKey("addresses.id"), nullable=False)

    # Snapshot of what to order, e.g. [{"food_item_id": 1, "quantity": 2, "selected_add_on_ids": [3]}]
    cart_snapshot: Mapped[str] = mapped_column(Text, nullable=False)
    payment_method: Mapped[str] = mapped_column(String(30), default="COD")
    special_instructions: Mapped[Optional[str]
                                 ] = mapped_column(String(255), nullable=True)

    scheduled_for: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, index=True)
    recurrence: Mapped[RecurrenceType] = mapped_column(
        Enum(RecurrenceType), default=RecurrenceType.NONE)
    recurrence_end_date: Mapped[Optional[datetime]
                                ] = mapped_column(DateTime, nullable=True)

    status: Mapped[ScheduledOrderStatus] = mapped_column(
        Enum(ScheduledOrderStatus), default=ScheduledOrderStatus.SCHEDULED, index=True)
    reminder_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    last_processed_at: Mapped[Optional[datetime]
                              ] = mapped_column(DateTime, nullable=True)
    failure_reason: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)
    created_order_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("orders.id"), nullable=True)

    customer: Mapped["Customer"] = relationship()
    restaurant: Mapped["Restaurant"] = relationship()
