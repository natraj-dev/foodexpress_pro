from __future__ import annotations

from datetime import date, datetime, time
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.reservation import ReservationStatus


class RestaurantTableCreate(BaseModel):
    table_number: str
    capacity: int = Field(default=2, ge=1)


class RestaurantTableOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    table_number: str
    capacity: int
    is_active: bool


class ReservationCreate(BaseModel):
    restaurant_id: int
    table_id: Optional[int] = None
    reservation_date: date
    reservation_time: time
    party_size: int = Field(default=2, ge=1)
    special_requests: Optional[str] = None


class ReservationStatusUpdate(BaseModel):
    status: ReservationStatus


class ReservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    restaurant_id: int
    table_id: Optional[int] = None
    customer_id: int
    reservation_date: date
    reservation_time: time
    party_size: int
    special_requests: Optional[str] = None
    status: ReservationStatus
    confirmation_code: Optional[str] = None
    created_at: datetime
