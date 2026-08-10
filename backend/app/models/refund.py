
from __future__ import annotations

import enum
from typing import Optional

from sqlalchemy import Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class RefundStatus(str, enum.Enum):
    REQUESTED = "REQUESTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    PROCESSED = "PROCESSED"


class RefundReason(str, enum.Enum):
    ORDER_CANCELLED = "ORDER_CANCELLED"
    ITEM_MISSING = "ITEM_MISSING"
    QUALITY_ISSUE = "QUALITY_ISSUE"
    WRONG_ITEM = "WRONG_ITEM"
    LATE_DELIVERY = "LATE_DELIVERY"
    OTHER = "OTHER"


class Refund(Base, TimestampMixin):
    __tablename__ = "refunds"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id"), unique=True, nullable=False)
    reason: Mapped[RefundReason] = mapped_column(
        Enum(RefundReason), nullable=False)
    reason_note: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)
    status: Mapped[RefundStatus] = mapped_column(
        Enum(RefundStatus), default=RefundStatus.REQUESTED, index=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    admin_note: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)
    refunded_to: Mapped[str] = mapped_column(
        String(20), default="WALLET")  # WALLET / ORIGINAL_PAYMENT_METHOD

    order: Mapped["Order"] = relationship(back_populates="refund")
