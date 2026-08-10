from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class DemandPredictionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    restaurant_id: int
    prediction_date: date
    predicted_orders: int
    predicted_peak_hour: Optional[int] = None
    top_predicted_items: List[dict] = []
    confidence: float
    ai_narrative: Optional[str] = None
