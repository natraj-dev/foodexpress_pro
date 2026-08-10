from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.user import UserRole


# ---------- Auth ----------
class UserRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: Optional[str] = Field(default=None, max_length=20)
    password: str = Field(min_length=8, max_length=100)
    role: UserRole = UserRole.CUSTOMER
    vehicle_type: Optional[str] = None
    vehicle_number: Optional[str] = None
    referral_code: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8, max_length=100)


class VerifyEmailRequest(BaseModel):
    token: str


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: "UserOut"


class RefreshTokenRequest(BaseModel):
    refresh_token: str


# ---------- User ----------
class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    role: UserRole
    is_active: bool
    is_email_verified: bool
    avatar_url: Optional[str] = None
    created_at: datetime


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=100)


# ---------- Customer profile (MODULE 2) ----------
class CustomerProfileUpdate(BaseModel):
    dietary_preference: Optional[str] = None
    preferred_cuisines: Optional[str] = None
    default_instructions: Optional[str] = None
    birthday_month: Optional[int] = Field(default=None, ge=1, le=12)
    birthday_day: Optional[int] = Field(default=None, ge=1, le=31)


class CustomerProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dietary_preference: Optional[str] = None
    preferred_cuisines: Optional[str] = None
    default_instructions: Optional[str] = None
    loyalty_points: int
    birthday_month: Optional[int] = None
    birthday_day: Optional[int] = None
    referral_code: Optional[str] = None
    user: UserOut


# ---------- Address ----------
class AddressCreate(BaseModel):
    label: str = "Home"
    line1: str
    line2: Optional[str] = None
    city: str
    state: str
    postal_code: str
    latitude: float
    longitude: float
    is_default: bool = False


class AddressUpdate(BaseModel):
    label: Optional[str] = None
    line1: Optional[str] = None
    line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_default: Optional[bool] = None


class AddressOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    label: str
    line1: str
    line2: Optional[str] = None
    city: str
    state: str
    postal_code: str
    latitude: float
    longitude: float
    is_default: bool


# ---------- Delivery Partner (MODULE 10) ----------
class DeliveryPartnerUpdate(BaseModel):
    vehicle_type: Optional[str] = None
    vehicle_number: Optional[str] = None
    license_number: Optional[str] = None
    is_available: Optional[bool] = None
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None


class DeliveryPartnerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vehicle_type: Optional[str] = None
    vehicle_number: Optional[str] = None
    license_number: Optional[str] = None
    is_verified: bool
    is_available: bool
    rating_avg: float
    total_deliveries: int
    user: UserOut


# ---------- Restaurant Owner ----------
class RestaurantOwnerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    business_pan: Optional[str] = None
    user: UserOut


Token.model_rebuild()
