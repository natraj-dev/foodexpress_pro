
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class RouteHistory(Base, TimestampMixin):
    """MODULE 35: a computed multi-stop route for a delivery partner's active deliveries."""
    __tablename__ = "route_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    partner_id: Mapped[int] = mapped_column(ForeignKey(
        "delivery_partners.id"), nullable=False, index=True)
    ordered_stop_ids: Mapped[str] = mapped_column(
        Text, nullable=False)  # JSON: ordered list of delivery ids
    total_distance_km: Mapped[float] = mapped_column(Float, default=0.0)
    total_estimated_minutes: Mapped[int] = mapped_column(Integer, default=0)
    traffic_factor: Mapped[float] = mapped_column(
        Float, default=1.0)  # >1.0 = slower than baseline

    partner: Mapped["DeliveryPartner"] = relationship()


class DeliveryEvent(Base, TimestampMixin):
    """MODULE 36: append-only timeline of everything that happened to a delivery."""
    __tablename__ = "delivery_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    delivery_id: Mapped[int] = mapped_column(
        ForeignKey("deliveries.id"), nullable=False, index=True)
    # ASSIGNED / PICKED_UP / LOCATION_PING / DELIVERED / REASSIGNED / FAILED
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    delivery: Mapped["Delivery"] = relationship()
