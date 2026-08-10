
from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class MembershipTier(str, enum.Enum):
    SILVER = "SILVER"
    GOLD = "GOLD"
    PLATINUM = "PLATINUM"


class MembershipPlan(Base, TimestampMixin):
    __tablename__ = "membership_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tier: Mapped[MembershipTier] = mapped_column(
        Enum(MembershipTier), unique=True, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    duration_days: Mapped[int] = mapped_column(Integer, default=30)
    discount_percent: Mapped[float] = mapped_column(Float, default=0.0)
    free_delivery: Mapped[bool] = mapped_column(Boolean, default=False)
    perks_description: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class CustomerMembership(Base, TimestampMixin):
    __tablename__ = "customer_memberships"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), unique=True, nullable=False)
    plan_id: Mapped[int] = mapped_column(
        ForeignKey("membership_plans.id"), nullable=False)

    started_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    auto_renew: Mapped[bool] = mapped_column(Boolean, default=False)

    customer: Mapped["Customer"] = relationship()
    plan: Mapped["MembershipPlan"] = relationship()
