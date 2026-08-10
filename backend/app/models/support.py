
from __future__ import annotations

import enum
from typing import List, Optional

from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class ComplaintCategory(str, enum.Enum):
    FOOD_QUALITY = "FOOD_QUALITY"
    DELIVERY_DELAY = "DELIVERY_DELAY"
    WRONG_ITEM = "WRONG_ITEM"
    MISSING_ITEM = "MISSING_ITEM"
    RIDER_BEHAVIOR = "RIDER_BEHAVIOR"
    PAYMENT_ISSUE = "PAYMENT_ISSUE"
    APP_ISSUE = "APP_ISSUE"
    OTHER = "OTHER"


class TicketStatus(str, enum.Enum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


class TicketPriority(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class Complaint(Base, TimestampMixin):
    __tablename__ = "complaints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), nullable=False, index=True)
    order_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("orders.id"), nullable=True)
    category: Mapped[ComplaintCategory] = mapped_column(
        Enum(ComplaintCategory), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    customer: Mapped["Customer"] = relationship()
    ticket: Mapped[Optional["SupportTicket"]] = relationship(
        back_populates="complaint", uselist=False)


class SupportTicket(Base, TimestampMixin):
    """MODULE 45: Ticket Tracking / Resolution Status / Customer Support Dashboard."""
    __tablename__ = "support_tickets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), nullable=False, index=True)
    complaint_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("complaints.id"), nullable=True)
    subject: Mapped[str] = mapped_column(String(150), nullable=False)
    status: Mapped[TicketStatus] = mapped_column(
        Enum(TicketStatus), default=TicketStatus.OPEN, index=True)
    priority: Mapped[TicketPriority] = mapped_column(
        Enum(TicketPriority), default=TicketPriority.MEDIUM)
    assigned_admin_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id"), nullable=True)
    resolution_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    customer: Mapped["Customer"] = relationship()
    complaint: Mapped[Optional["Complaint"]
                      ] = relationship(back_populates="ticket")
