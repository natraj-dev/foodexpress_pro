from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.membership import MembershipTier


class MembershipPlanCreate(BaseModel):
    tier: MembershipTier
    price: float = Field(ge=0)
    duration_days: int = Field(default=30, ge=1)
    discount_percent: float = Field(default=0.0, ge=0, le=100)
    free_delivery: bool = False
    perks_description: Optional[str] = None


class MembershipPlanUpdate(BaseModel):
    price: Optional[float] = None
    duration_days: Optional[int] = None
    discount_percent: Optional[float] = None
    free_delivery: Optional[bool] = None
    perks_description: Optional[str] = None
    is_active: Optional[bool] = None


class MembershipPlanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tier: MembershipTier
    price: float
    duration_days: int
    discount_percent: float
    free_delivery: bool
    perks_description: Optional[str] = None
    is_active: bool


class MembershipSubscribeRequest(BaseModel):
    plan_id: int
    payment_method: str = "WALLET"
    auto_renew: bool = False


class CustomerMembershipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    plan: MembershipPlanOut
    started_at: datetime
    expires_at: datetime
    is_active: bool
    auto_renew: bool
