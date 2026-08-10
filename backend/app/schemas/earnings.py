from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class DeliveryEarningOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    delivery_id: int
    earning_date: date
    base_amount: float
    distance_bonus: float
    peak_hour_incentive: float
    tip_amount: float
    total_amount: float
    is_paid_out: bool
    payout_batch_ref: Optional[str] = None


class EarningsSummary(BaseModel):
    today_total: float
    week_total: float
    month_total: float
    unpaid_total: float
    daily_breakdown: List[dict]  # [{date, total}]
