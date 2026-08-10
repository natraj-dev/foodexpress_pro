from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ReviewCreate(BaseModel):
    order_id: int
    restaurant_rating: float = Field(ge=1, le=5)
    food_rating: float = Field(ge=1, le=5)
    delivery_rating: Optional[float] = Field(default=None, ge=1, le=5)
    comment: Optional[str] = None


class ReviewOwnerResponse(BaseModel):
    owner_response: str


class ReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    customer_id: int
    restaurant_id: int
    restaurant_rating: float
    food_rating: float
    delivery_rating: Optional[float] = None
    comment: Optional[str] = None
    owner_response: Optional[str] = None
    is_flagged: bool
    created_at: datetime
