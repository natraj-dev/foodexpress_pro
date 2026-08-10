from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.scheduled_order import RecurrenceType, ScheduledOrderStatus


class ScheduledCartItem(BaseModel):
    food_item_id: int
    quantity: int = Field(default=1, ge=1)
    selected_add_on_ids: Optional[List[int]] = None


class ScheduledOrderCreate(BaseModel):
    restaurant_id: int
    delivery_address_id: int
    items: List[ScheduledCartItem]
    payment_method: str = "COD"
    special_instructions: Optional[str] = None
    scheduled_for: datetime
    recurrence: RecurrenceType = RecurrenceType.NONE
    recurrence_end_date: Optional[datetime] = None


class ScheduledOrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    restaurant_id: int
    delivery_address_id: int
    payment_method: str
    special_instructions: Optional[str] = None
    scheduled_for: datetime
    recurrence: RecurrenceType
    recurrence_end_date: Optional[datetime] = None
    status: ScheduledOrderStatus
    reminder_sent: bool
    last_processed_at: Optional[datetime] = None
    failure_reason: Optional[str] = None
    created_order_id: Optional[int] = None
    created_at: datetime
