from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict


class PlatformSettingsUpdate(BaseModel):
    platform_name: Optional[str] = None
    support_email: Optional[str] = None
    support_phone: Optional[str] = None
    maintenance_mode: Optional[bool] = None
    tax_percent: Optional[float] = None
    delivery_base_fee: Optional[float] = None
    delivery_per_km_fee: Optional[float] = None
    free_delivery_above: Optional[float] = None
    payment_gateway_provider: Optional[str] = None
    payment_gateway_public_key: Optional[str] = None
    cod_enabled: Optional[bool] = None
    email_notifications_enabled: Optional[bool] = None
    sms_notifications_enabled: Optional[bool] = None
    push_notifications_enabled: Optional[bool] = None
    smtp_host: Optional[str] = None
    smtp_sender_email: Optional[str] = None
    sms_provider: Optional[str] = None
    auto_backup_enabled: Optional[bool] = None
    backup_frequency_hours: Optional[int] = None
    referral_bonus_amount: Optional[float] = None
    cashback_percent: Optional[float] = None


class PlatformSettingsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    platform_name: str
    support_email: str
    support_phone: Optional[str] = None
    maintenance_mode: bool
    tax_percent: float
    delivery_base_fee: float
    delivery_per_km_fee: float
    free_delivery_above: Optional[float] = None
    payment_gateway_provider: str
    payment_gateway_public_key: Optional[str] = None
    cod_enabled: bool
    email_notifications_enabled: bool
    sms_notifications_enabled: bool
    push_notifications_enabled: bool
    smtp_host: Optional[str] = None
    smtp_sender_email: Optional[str] = None
    sms_provider: Optional[str] = None
    auto_backup_enabled: bool
    backup_frequency_hours: int
    referral_bonus_amount: float
    cashback_percent: float
