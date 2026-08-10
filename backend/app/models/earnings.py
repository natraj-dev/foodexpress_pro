
from __future__ import annotations

from datetime import date as date_type
from typing import Optional

from sqlalchemy import Boolean, Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class DeliveryEarning(Base, TimestampMixin):
    __tablename__ = "delivery_earnings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    partner_id: Mapped[int] = mapped_column(ForeignKey(
        "delivery_partners.id"), nullable=False, index=True)
    delivery_id: Mapped[int] = mapped_column(
        ForeignKey("deliveries.id"), unique=True, nullable=False)

    earning_date: Mapped[date_type] = mapped_column(
        Date, nullable=False, index=True)
    base_amount: Mapped[float] = mapped_column(Float, default=0.0)
    distance_bonus: Mapped[float] = mapped_column(Float, default=0.0)
    peak_hour_incentive: Mapped[float] = mapped_column(Float, default=0.0)
    tip_amount: Mapped[float] = mapped_column(Float, default=0.0)
    total_amount: Mapped[float] = mapped_column(Float, default=0.0)

    is_paid_out: Mapped[bool] = mapped_column(Boolean, default=False)
    payout_batch_ref: Mapped[Optional[str]] = mapped_column(
        String(64), nullable=True)

    partner: Mapped["DeliveryPartner"] = relationship()
    delivery: Mapped["Delivery"] = relationship()
