
from __future__ import annotations

from typing import Optional

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class Review(Base, TimestampMixin):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id"), unique=True, nullable=False)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), nullable=False)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False)
    delivery_partner_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("delivery_partners.id"), nullable=True)

    # MODULE 15: Restaurant Reviews / Food Ratings / Delivery Ratings
    restaurant_rating: Mapped[float] = mapped_column(
        Float, nullable=False)  # 1-5
    food_rating: Mapped[float] = mapped_column(Float, nullable=False)  # 1-5
    delivery_rating: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True)  # 1-5
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # MODULE 15: Review Management -- restaurant owner can respond
    owner_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_flagged: Mapped[bool] = mapped_column(Boolean, default=False)

    order: Mapped["Order"] = relationship(back_populates="review")
    restaurant: Mapped["Restaurant"] = relationship(back_populates="reviews")
