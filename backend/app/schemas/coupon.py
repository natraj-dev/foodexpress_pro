from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.coupon import CouponType, CouponScope, CouponTrigger


class CouponCreate(BaseModel):
    code: str = Field(min_length=3, max_length=30)
    description: Optional[str] = None
    scope: CouponScope = CouponScope.PLATFORM_WIDE
    restaurant_id: Optional[int] = None
    coupon_type: CouponType
    value: float = 0.0
    max_discount_amount: Optional[float] = None
    min_order_value: float = 0.0
    valid_until: datetime
    usage_limit_per_user: int = 1
    total_usage_limit: Optional[int] = None


class CouponUpdate(BaseModel):
    description: Optional[str] = None
    value: Optional[float] = None
    max_discount_amount: Optional[float] = None
    min_order_value: Optional[float] = None
    valid_until: Optional[datetime] = None
    is_active: Optional[bool] = None


class CouponOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    description: Optional[str] = None
    scope: CouponScope
    restaurant_id: Optional[int] = None
    trigger: CouponTrigger
    assigned_to_user_id: Optional[int] = None
    coupon_type: CouponType
    value: float
    max_discount_amount: Optional[float] = None
    min_order_value: float
    valid_from: datetime
    valid_until: datetime
    usage_limit_per_user: int
    total_usage_limit: Optional[int] = None
    times_used: int
    is_active: bool
