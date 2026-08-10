from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.payment import PaymentMethod, PaymentStatus, WalletTransactionType


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    method: PaymentMethod
    status: PaymentStatus
    amount: float
    transaction_ref: Optional[str] = None
    created_at: datetime


class WalletRechargeRequest(BaseModel):
    amount: float = Field(gt=0, le=50000)
    method: PaymentMethod = PaymentMethod.CARD


class WalletOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    balance: float


class WalletTransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: WalletTransactionType
    amount: float
    balance_after: float
    description: Optional[str] = None
    created_at: datetime
