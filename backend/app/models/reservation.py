
from __future__ import annotations

import enum
from datetime import date as date_type, datetime, time as time_type
from typing import Optional

from sqlalchemy import Boolean, Date, Enum, ForeignKey, Integer, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class ReservationStatus(str, enum.Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"
    NO_SHOW = "NO_SHOW"


class RestaurantTable(Base, TimestampMixin):
    """Seat inventory a restaurant can offer for dine-in booking."""
    __tablename__ = "restaurant_tables"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False)
    table_number: Mapped[str] = mapped_column(String(20), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, default=2)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class TableReservation(Base, TimestampMixin):
    __tablename__ = "table_reservations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False)
    table_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("restaurant_tables.id"), nullable=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), nullable=False)

    reservation_date: Mapped[date_type] = mapped_column(Date, nullable=False)
    reservation_time: Mapped[time_type] = mapped_column(Time, nullable=False)
    party_size: Mapped[int] = mapped_column(Integer, default=2)
    special_requests: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)
    status: Mapped[ReservationStatus] = mapped_column(
        Enum(ReservationStatus), default=ReservationStatus.PENDING, index=True)
    confirmation_code: Mapped[Optional[str]] = mapped_column(
        String(12), nullable=True)

    restaurant: Mapped["Restaurant"] = relationship()
    table: Mapped[Optional["RestaurantTable"]] = relationship()
    customer: Mapped["Customer"] = relationship()
