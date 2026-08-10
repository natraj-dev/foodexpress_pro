from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.group_order import GroupOrderStatus


class GroupOrderCreate(BaseModel):
    restaurant_id: int
    delivery_address_id: Optional[int] = None


class GroupOrderItemAdd(BaseModel):
    food_item_id: int
    quantity: int = Field(default=1, ge=1)
    selected_add_on_ids: Optional[List[int]] = None


class GroupOrderItemOut(BaseModel):
    id: int
    food_item_id: int
    food_item_name: str
    quantity: int
    unit_price: float
    line_total: float


class GroupOrderMemberOut(BaseModel):
    id: int
    customer_id: int
    display_name: str
    is_host: bool
    has_finalized: bool
    items: List[GroupOrderItemOut] = []
    subtotal: float = 0.0


class GroupOrderOut(BaseModel):
    id: int
    restaurant_id: int
    restaurant_name: str
    join_code: str
    status: GroupOrderStatus
    delivery_address_id: Optional[int] = None
    order_id: Optional[int] = None
    members: List[GroupOrderMemberOut] = []
    grand_total: float = 0.0
    created_at: datetime
