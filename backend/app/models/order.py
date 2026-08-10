
from __future__ import annotations

import enum
from typing import List, Optional

from sqlalchemy import Boolean, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class OrderStatus(str, enum.Enum):
    PLACED = "PLACED"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    COOKING = "COOKING"
    READY_FOR_PICKUP = "READY_FOR_PICKUP"
    OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


class Cart(Base, TimestampMixin):
    __tablename__ = "carts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), unique=True, nullable=False)
    restaurant_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("restaurants.id"), nullable=True)
    coupon_code: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True)

    items: Mapped[List["CartItem"]] = relationship(
        back_populates="cart", cascade="all, delete-orphan")


class CartItem(Base, TimestampMixin):
    __tablename__ = "cart_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    cart_id: Mapped[int] = mapped_column(
        ForeignKey("carts.id"), nullable=False)
    food_item_id: Mapped[int] = mapped_column(
        ForeignKey("food_items.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    selected_add_on_ids: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True)  # JSON list
    special_instructions: Mapped[Optional[str]
                                 ] = mapped_column(String(255), nullable=True)

    cart: Mapped["Cart"] = relationship(back_populates="items")
    food_item: Mapped["FoodItem"] = relationship()


class Order(Base, TimestampMixin):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_number: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False, index=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), nullable=False)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False)
    branch_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("restaurant_branches.id"), nullable=True)
    delivery_address_id: Mapped[int] = mapped_column(
        ForeignKey("addresses.id"), nullable=False)

    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus), default=OrderStatus.PLACED, index=True)
    rejection_reason: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)
    cancellation_reason: Mapped[Optional[str]
                                ] = mapped_column(String(255), nullable=True)

    subtotal: Mapped[float] = mapped_column(Float, nullable=False)
    tax_amount: Mapped[float] = mapped_column(Float, default=0.0)
    delivery_fee: Mapped[float] = mapped_column(Float, default=0.0)
    discount_amount: Mapped[float] = mapped_column(Float, default=0.0)
    total_amount: Mapped[float] = mapped_column(Float, nullable=False)
    coupon_code: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True)

    payment_method: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True)
    is_paid: Mapped[bool] = mapped_column(Boolean, default=False)
    special_instructions: Mapped[Optional[str]
                                 ] = mapped_column(String(255), nullable=True)
    estimated_delivery_minutes: Mapped[int] = mapped_column(
        Integer, default=35)
    reordered_from_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("orders.id"), nullable=True)

    items: Mapped[List["OrderItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan")
    delivery: Mapped[Optional["Delivery"]] = relationship(
        back_populates="order", uselist=False, cascade="all, delete-orphan")
    payment: Mapped[Optional["Payment"]] = relationship(
        back_populates="order", uselist=False, cascade="all, delete-orphan")
    review: Mapped[Optional["Review"]] = relationship(
        back_populates="order", uselist=False)
    refund: Mapped[Optional["Refund"]] = relationship(
        back_populates="order", uselist=False)
    branch: Mapped[Optional["RestaurantBranch"]
                   ] = relationship(back_populates="orders")
    restaurant: Mapped["Restaurant"] = relationship()
    customer: Mapped["Customer"] = relationship()
    delivery_address: Mapped["Address"] = relationship()


class OrderItem(Base, TimestampMixin):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id"), nullable=False)
    food_item_id: Mapped[int] = mapped_column(
        ForeignKey("food_items.id"), nullable=False)
    food_item_name: Mapped[str] = mapped_column(
        String(150), nullable=False)  # snapshot at order time
    unit_price: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    add_ons_price: Mapped[float] = mapped_column(Float, default=0.0)
    selected_add_on_names: Mapped[Optional[str]
                                  ] = mapped_column(String(255), nullable=True)
    line_total: Mapped[float] = mapped_column(Float, nullable=False)

    order: Mapped["Order"] = relationship(back_populates="items")
    food_item: Mapped["FoodItem"] = relationship()
