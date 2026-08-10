
from __future__ import annotations

from typing import Optional

from sqlalchemy import Boolean, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base_class import Base, TimestampMixin


class PlatformSettings(Base, TimestampMixin):
    __tablename__ = "platform_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)

    # Platform Configuration
    platform_name: Mapped[str] = mapped_column(
        String(120), default="FoodExpress Pro")
    support_email: Mapped[str] = mapped_column(
        String(190), default="support@foodexpresspro.com")
    support_phone: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True)
    maintenance_mode: Mapped[bool] = mapped_column(Boolean, default=False)

    # Tax Management
    tax_percent: Mapped[float] = mapped_column(Float, default=5.0)

    # Delivery Charges
    delivery_base_fee: Mapped[float] = mapped_column(Float, default=25.0)
    delivery_per_km_fee: Mapped[float] = mapped_column(Float, default=6.0)
    free_delivery_above: Mapped[Optional[float]
                                ] = mapped_column(Float, nullable=True)

    # Payment Gateway Settings
    payment_gateway_provider: Mapped[str] = mapped_column(
        String(50), default="mock_gateway")
    payment_gateway_public_key: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)
    cod_enabled: Mapped[bool] = mapped_column(Boolean, default=True)

    # Notification Settings / Email & SMS Configuration
    email_notifications_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True)
    sms_notifications_enabled: Mapped[bool] = mapped_column(
        Boolean, default=False)
    push_notifications_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True)
    smtp_host: Mapped[Optional[str]] = mapped_column(
        String(150), nullable=True)
    smtp_sender_email: Mapped[Optional[str]] = mapped_column(
        String(190), nullable=True)
    sms_provider: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True)

    # Backup & Recovery
    auto_backup_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    backup_frequency_hours: Mapped[int] = mapped_column(Integer, default=24)
    last_backup_note: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)

    # Referral program (feeds MODULE 13)
    referral_bonus_amount: Mapped[float] = mapped_column(Float, default=50.0)
    cashback_percent: Mapped[float] = mapped_column(Float, default=2.0)
