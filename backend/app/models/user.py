
from __future__ import annotations

import enum
from datetime import datetime
from typing import List, Optional

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class UserRole(str, enum.Enum):
    """Backing enum for the 'Roles' table required by the RBAC spec."""
    CUSTOMER = "CUSTOMER"
    RESTAURANT_OWNER = "RESTAURANT_OWNER"
    DELIVERY_PARTNER = "DELIVERY_PARTNER"
    ADMIN = "ADMIN"


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(
        String(190), unique=True, index=True, nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(
        String(20), unique=True, nullable=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole), nullable=False, default=UserRole.CUSTOMER)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_email_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    avatar_url: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True)
    last_login_at: Mapped[Optional[datetime]
                          ] = mapped_column(DateTime, nullable=True)

    customer_profile: Mapped[Optional["Customer"]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    owner_profile: Mapped[Optional["RestaurantOwner"]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    delivery_profile: Mapped[Optional["DeliveryPartner"]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    addresses: Mapped[List["Address"]] = relationship(
        back_populates="user", cascade="all, delete-orphan")
    wallet: Mapped[Optional["Wallet"]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan")
    notifications: Mapped[List["Notification"]] = relationship(
        back_populates="user", cascade="all, delete-orphan")


class Customer(Base, TimestampMixin):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), unique=True, nullable=False)

    # MODULE 2: Order Preferences (dietary preference, spice level, default instructions, etc.)
    dietary_preference: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True)  # VEG / NON_VEG / VEGAN / ANY
    preferred_cuisines: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True)  # comma separated
    default_instructions: Mapped[Optional[str]
                                 ] = mapped_column(String(255), nullable=True)
    loyalty_points: Mapped[int] = mapped_column(Integer, default=0)
    # MODULE 43: birthday coupons -- month/day only (no year) so no full date-of-birth is ever stored
    birthday_month: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True)
    birthday_day: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    # MODULE 43: referral program
    referral_code: Mapped[Optional[str]] = mapped_column(
        String(12), unique=True, nullable=True, index=True)
    referred_by_code: Mapped[Optional[str]] = mapped_column(
        String(12), nullable=True)

    user: Mapped["User"] = relationship(back_populates="customer_profile")
    favorites: Mapped[List["Favorite"]] = relationship(
        back_populates="customer", cascade="all, delete-orphan")


class RestaurantOwner(Base, TimestampMixin):
    __tablename__ = "restaurant_owners"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), unique=True, nullable=False)
    business_pan: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True)

    user: Mapped["User"] = relationship(back_populates="owner_profile")
    restaurants: Mapped[List["Restaurant"]
                        ] = relationship(back_populates="owner")


class DeliveryPartner(Base, TimestampMixin):
    __tablename__ = "delivery_partners"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), unique=True, nullable=False)

    # MODULE 10: Vehicle Details / Profile Verification / Availability Status
    vehicle_type: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True)  # BIKE / SCOOTER / BICYCLE / CAR
    vehicle_number: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True)
    license_number: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    verification_document_url: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True)
    is_available: Mapped[bool] = mapped_column(Boolean, default=False)
    current_lat: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    current_lng: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    rating_avg: Mapped[float] = mapped_column(Float, default=5.0)
    total_deliveries: Mapped[int] = mapped_column(Integer, default=0)

    user: Mapped["User"] = relationship(back_populates="delivery_profile")
    deliveries: Mapped[List["Delivery"]] = relationship(
        back_populates="partner")


class Address(Base, TimestampMixin):
    __tablename__ = "addresses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False)

    # Home / Work / Other / Saved Location
    label: Mapped[str] = mapped_column(String(50), default="Home")
    line1: Mapped[str] = mapped_column(String(255), nullable=False)
    line2: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    postal_code: Mapped[str] = mapped_column(String(20), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)

    user: Mapped["User"] = relationship(back_populates="addresses")


class Favorite(Base, TimestampMixin):
    """MODULE 2: Favorite Restaurants."""
    __tablename__ = "favorites"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), nullable=False)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False)

    customer: Mapped["Customer"] = relationship(back_populates="favorites")
    restaurant: Mapped["Restaurant"] = relationship(
        back_populates="favorited_by")
