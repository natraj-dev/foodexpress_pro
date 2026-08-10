
from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class DeliveryStatus(str, enum.Enum):
    UNASSIGNED = "UNASSIGNED"
    ASSIGNED = "ASSIGNED"
    PICKED_UP = "PICKED_UP"
    EN_ROUTE = "EN_ROUTE"
    DELIVERED = "DELIVERED"
    FAILED = "FAILED"


class Delivery(Base, TimestampMixin):
    __tablename__ = "deliveries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id"), unique=True, nullable=False)
    partner_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("delivery_partners.id"), nullable=True)

    status: Mapped[DeliveryStatus] = mapped_column(
        Enum(DeliveryStatus), default=DeliveryStatus.UNASSIGNED, index=True)

    pickup_lat: Mapped[float] = mapped_column(Float, default=0.0)
    pickup_lng: Mapped[float] = mapped_column(Float, default=0.0)
    drop_lat: Mapped[float] = mapped_column(Float, default=0.0)
    drop_lng: Mapped[float] = mapped_column(Float, default=0.0)

    # MODULE 11: Live Delivery Status / Delivery Route (current live position of the partner for this delivery)
    current_lat: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    current_lng: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    distance_km: Mapped[float] = mapped_column(Float, default=0.0)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=30)

    assigned_at: Mapped[Optional[datetime]
                        ] = mapped_column(DateTime, nullable=True)
    picked_up_at: Mapped[Optional[datetime]
                         ] = mapped_column(DateTime, nullable=True)
    delivered_at: Mapped[Optional[datetime]
                         ] = mapped_column(DateTime, nullable=True)

    # MODULE 36: Delivery Completion Confirmation -- customer shares this code with the rider on arrival
    delivery_otp: Mapped[Optional[str]] = mapped_column(
        String(6), nullable=True)
    reassignment_count: Mapped[int] = mapped_column(Integer, default=0)

    order: Mapped["Order"] = relationship(back_populates="delivery")
    partner: Mapped[Optional["DeliveryPartner"]
                    ] = relationship(back_populates="deliveries")
