from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.order import OrderStatus


# ---------- MODULE 7: Cart ----------
class CartItemAdd(BaseModel):
    food_item_id: int
    quantity: int = Field(default=1, ge=1)
    selected_add_on_ids: Optional[List[int]] = None
    special_instructions: Optional[str] = None


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1)


class CartItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    food_item_id: int
    food_item_name: str
    unit_price: float
    quantity: int
    add_ons_total: float
    selected_add_on_names: List[str] = []
    special_instructions: Optional[str] = None
    line_total: float


class CartOut(BaseModel):
    restaurant_id: Optional[int] = None
    restaurant_name: Optional[str] = None
    items: List[CartItemOut] = []
    coupon_code: Optional[str] = None
    subtotal: float = 0.0
    discount_amount: float = 0.0
    estimated_tax: float = 0.0
    estimated_delivery_fee: float = 0.0
    estimated_total: float = 0.0


class ApplyCouponRequest(BaseModel):
    coupon_code: str


# ---------- MODULE 8: Orders ----------
class CheckoutRequest(BaseModel):
    delivery_address_id: int
    payment_method: str  # CARD / UPI / NET_BANKING / COD / WALLET
    special_instructions: Optional[str] = None


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
    reason: Optional[str] = None  # rejection_reason / cancellation_reason


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    food_item_id: int
    food_item_name: str
    unit_price: float
    quantity: int
    add_ons_price: float
    selected_add_on_names: Optional[str] = None
    line_total: float


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_number: str
    customer_id: int
    restaurant_id: int
    branch_id: Optional[int] = None
    delivery_address_id: int
    status: OrderStatus
    rejection_reason: Optional[str] = None
    cancellation_reason: Optional[str] = None
    subtotal: float
    tax_amount: float
    delivery_fee: float
    discount_amount: float
    total_amount: float
    coupon_code: Optional[str] = None
    payment_method: Optional[str] = None
    is_paid: bool
    special_instructions: Optional[str] = None
    estimated_delivery_minutes: int
    created_at: datetime
    items: List[OrderItemOut] = []


class OrderSummary(BaseModel):
    """Lightweight row for order-list views."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_number: str
    restaurant_id: int
    status: OrderStatus
    total_amount: float
    created_at: datetime
