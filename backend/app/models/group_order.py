
from __future__ import annotations

import enum
import secrets
import string
from typing import List, Optional

from sqlalchemy import Boolean, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


def generate_join_code() -> str:
    return "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))


class GroupOrderStatus(str, enum.Enum):
    OPEN = "OPEN"
    LOCKED = "LOCKED"
    PLACED = "PLACED"
    CANCELLED = "CANCELLED"


class GroupOrder(Base, TimestampMixin):
    __tablename__ = "group_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    host_customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), nullable=False)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False)
    delivery_address_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("addresses.id"), nullable=True)

    join_code: Mapped[str] = mapped_column(
        String(8), unique=True, default=generate_join_code, index=True)
    status: Mapped[GroupOrderStatus] = mapped_column(
        Enum(GroupOrderStatus), default=GroupOrderStatus.OPEN, index=True)
    order_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("orders.id"), nullable=True)

    restaurant: Mapped["Restaurant"] = relationship()
    members: Mapped[List["GroupOrderMember"]] = relationship(
        back_populates="group_order", cascade="all, delete-orphan")


class GroupOrderMember(Base, TimestampMixin):
    __tablename__ = "group_order_members"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    group_order_id: Mapped[int] = mapped_column(
        ForeignKey("group_orders.id"), nullable=False)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    is_host: Mapped[bool] = mapped_column(Boolean, default=False)
    has_finalized: Mapped[bool] = mapped_column(Boolean, default=False)

    group_order: Mapped["GroupOrder"] = relationship(back_populates="members")
    items: Mapped[List["GroupOrderItem"]] = relationship(
        back_populates="member", cascade="all, delete-orphan")


class GroupOrderItem(Base, TimestampMixin):
    __tablename__ = "group_order_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    member_id: Mapped[int] = mapped_column(
        ForeignKey("group_order_members.id"), nullable=False)
    food_item_id: Mapped[int] = mapped_column(
        ForeignKey("food_items.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    selected_add_on_ids: Mapped[Optional[str]
                                ] = mapped_column(Text, nullable=True)

    member: Mapped["GroupOrderMember"] = relationship(back_populates="items")
    food_item: Mapped["FoodItem"] = relationship()
