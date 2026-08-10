from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.delivery import DeliveryStatus


class LocationUpdate(BaseModel):
    latitude: float
    longitude: float


class DeliveryStatusUpdate(BaseModel):
    status: DeliveryStatus
    otp: Optional[str] = None  # MODULE 36: required to confirm the DELIVERED transition


class DeliveryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    partner_id: Optional[int] = None
    status: DeliveryStatus
    pickup_lat: float
    pickup_lng: float
    drop_lat: float
    drop_lng: float
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    distance_km: float
    estimated_minutes: int
    assigned_at: Optional[datetime] = None
    picked_up_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
