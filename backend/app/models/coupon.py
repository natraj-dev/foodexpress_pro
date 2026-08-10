
from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class CouponType(str, enum.Enum):
    PERCENTAGE = "PERCENTAGE"
    FLAT = "FLAT"
    FREE_DELIVERY = "FREE_DELIVERY"
    # MODULE 43: credits the wallet instead of discounting the order total
    CASHBACK = "CASHBACK"


class CouponScope(str, enum.Enum):
    PLATFORM_WIDE = "PLATFORM_WIDE"   # Festival Offers / Promo Campaigns
    RESTAURANT_SPECIFIC = "RESTAURANT_SPECIFIC"  # Restaurant Discounts


class CouponTrigger(str, enum.Enum):
    """MODULE 43: how this coupon came to exist -- informational + drives auto-issuance logic."""
    MANUAL = "MANUAL"
    REFERRAL = "REFERRAL"
    BIRTHDAY = "BIRTHDAY"
    LOYALTY = "LOYALTY"


class Coupon(Base, TimestampMixin):
    __tablename__ = "coupons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)
    scope: Mapped[CouponScope] = mapped_column(
        Enum(CouponScope), default=CouponScope.PLATFORM_WIDE)
    restaurant_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("restaurants.id"), nullable=True)
    trigger: Mapped[CouponTrigger] = mapped_column(
        Enum(CouponTrigger), default=CouponTrigger.MANUAL)
    # MODULE 43: personal coupons (referral / birthday rewards) are locked to one user
    assigned_to_user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id"), nullable=True)

    coupon_type: Mapped[CouponType] = mapped_column(
        Enum(CouponType), nullable=False)
    # % or flat amount, ignored for FREE_DELIVERY
    value: Mapped[float] = mapped_column(Float, nullable=False)
    max_discount_amount: Mapped[Optional[float]
                                ] = mapped_column(Float, nullable=True)
    min_order_value: Mapped[float] = mapped_column(Float, default=0.0)

    valid_from: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow)
    valid_until: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    usage_limit_per_user: Mapped[int] = mapped_column(Integer, default=1)
    total_usage_limit: Mapped[Optional[int]
                              ] = mapped_column(Integer, nullable=True)
    times_used: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    restaurant: Mapped[Optional["Restaurant"]] = relationship()
