
from __future__ import annotations

import enum
from typing import List, Optional

from sqlalchemy import Boolean, Enum, Float, ForeignKey, Integer, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class RestaurantStatus(str, enum.Enum):
    PENDING_VERIFICATION = "PENDING_VERIFICATION"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    SUSPENDED = "SUSPENDED"


class Restaurant(Base, TimestampMixin):
    __tablename__ = "restaurants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("restaurant_owners.id"), nullable=False)

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cuisine_types: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)  # comma separated

    # MODULE 3: Business Verification
    gst_number: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True)
    license_number: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True)
    gst_document_url: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True)
    license_document_url: Mapped[Optional[str]
                                 ] = mapped_column(String(500), nullable=True)
    status: Mapped[RestaurantStatus] = mapped_column(
        Enum(RestaurantStatus), default=RestaurantStatus.PENDING_VERIFICATION)
    rejection_reason: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)

    # MODULE 4: Restaurant Profile
    logo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    banner_url: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True)
    gallery_urls: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True)  # JSON-encoded list
    opening_time: Mapped[Optional[str]] = mapped_column(
        String(5), default="09:00")
    closing_time: Mapped[Optional[str]] = mapped_column(
        String(5), default="23:00")
    is_open_now: Mapped[bool] = mapped_column(Boolean, default=True)
    delivery_radius_km: Mapped[float] = mapped_column(Float, default=5.0)

    # Location (primary / HQ location)
    address_line: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    latitude: Mapped[float] = mapped_column(Float, default=0.0)
    longitude: Mapped[float] = mapped_column(Float, default=0.0)

    avg_rating: Mapped[float] = mapped_column(Float, default=0.0)
    total_reviews: Mapped[int] = mapped_column(Integer, default=0)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)

    owner: Mapped["RestaurantOwner"] = relationship(
        back_populates="restaurants")
    branches: Mapped[List["RestaurantBranch"]] = relationship(
        back_populates="restaurant", cascade="all, delete-orphan")
    menu_categories: Mapped[List["MenuCategory"]] = relationship(
        back_populates="restaurant", cascade="all, delete-orphan")
    food_items: Mapped[List["FoodItem"]] = relationship(
        back_populates="restaurant", cascade="all, delete-orphan")
    favorited_by: Mapped[List["Favorite"]] = relationship(
        back_populates="restaurant")
    reviews: Mapped[List["Review"]] = relationship(back_populates="restaurant")


class RestaurantBranch(Base, TimestampMixin):
    """MODULE 27 - Multi-Branch Restaurant Management."""
    __tablename__ = "restaurant_branches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False)

    branch_name: Mapped[str] = mapped_column(String(150), nullable=False)
    branch_manager_name: Mapped[Optional[str]
                                ] = mapped_column(String(120), nullable=True)
    branch_manager_phone: Mapped[Optional[str]
                                 ] = mapped_column(String(20), nullable=True)
    address_line: Mapped[str] = mapped_column(String(255), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, default=0.0)
    longitude: Mapped[float] = mapped_column(Float, default=0.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    restaurant: Mapped["Restaurant"] = relationship(back_populates="branches")
    orders: Mapped[List["Order"]] = relationship(back_populates="branch")
