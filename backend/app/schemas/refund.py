from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.refund import RefundStatus, RefundReason


class RefundCreate(BaseModel):
    order_id: int
    reason: RefundReason
    reason_note: Optional[str] = None


class RefundDecision(BaseModel):
    status: RefundStatus
    admin_note: Optional[str] = None
    refunded_to: str = "WALLET"


class RefundOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    reason: RefundReason
    reason_note: Optional[str] = None
    status: RefundStatus
    amount: float
    admin_note: Optional[str] = None
    refunded_to: str
    created_at: datetime
