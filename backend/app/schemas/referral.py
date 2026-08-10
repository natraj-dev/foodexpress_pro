from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.referral import ReferralStatus


class ReferralOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    referrer_user_id: int
    referred_user_id: int
    status: ReferralStatus
    reward_amount: float


class MyReferralSummary(BaseModel):
    referral_code: str
    total_referred: int
    total_rewarded: int
    total_earned: float
