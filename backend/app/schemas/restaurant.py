from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.restaurant import RestaurantStatus


# ---------- MODULE 3: Registration & Verification ----------
class RestaurantRegister(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: Optional[str] = None
    cuisine_types: Optional[str] = None
    gst_number: Optional[str] = None
    license_number: Optional[str] = None
    gst_document_url: Optional[str] = None
    license_document_url: Optional[str] = None
    address_line: str
    city: str
    latitude: float
    longitude: float
    opening_time: str = "09:00"
    closing_time: str = "23:00"
    delivery_radius_km: float = 5.0


class RestaurantApproval(BaseModel):
    status: RestaurantStatus
    rejection_reason: Optional[str] = None


# ---------- MODULE 4: Restaurant Management ----------
class RestaurantUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    cuisine_types: Optional[str] = None
    logo_url: Optional[str] = None
    banner_url: Optional[str] = None
    opening_time: Optional[str] = None
    closing_time: Optional[str] = None
    is_open_now: Optional[bool] = None
    delivery_radius_km: Optional[float] = None
    address_line: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class RestaurantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    name: str
    description: Optional[str] = None
    cuisine_types: Optional[str] = None
    status: RestaurantStatus
    logo_url: Optional[str] = None
    banner_url: Optional[str] = None
    opening_time: Optional[str] = None
    closing_time: Optional[str] = None
    is_open_now: bool
    delivery_radius_km: float
    address_line: Optional[str] = None
    city: Optional[str] = None
    latitude: float
    longitude: float
    avg_rating: float
    total_reviews: int
    is_featured: bool
    created_at: datetime


class RestaurantListItem(BaseModel):
    """Lightweight card for restaurant discovery / listing pages."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    cuisine_types: Optional[str] = None
    logo_url: Optional[str] = None
    banner_url: Optional[str] = None
    avg_rating: float
    total_reviews: int
    is_open_now: bool
    city: Optional[str] = None
    is_featured: bool


# ---------- MODULE 27: Multi-Branch ----------
class BranchCreate(BaseModel):
    branch_name: str
    branch_manager_name: Optional[str] = None
    branch_manager_phone: Optional[str] = None
    address_line: str
    city: str
    latitude: float
    longitude: float


class BranchUpdate(BaseModel):
    branch_name: Optional[str] = None
    branch_manager_name: Optional[str] = None
    branch_manager_phone: Optional[str] = None
    address_line: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_active: Optional[bool] = None


class BranchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    restaurant_id: int
    branch_name: str
    branch_manager_name: Optional[str] = None
    branch_manager_phone: Optional[str] = None
    address_line: str
    city: str
    latitude: float
    longitude: float
    is_active: bool
