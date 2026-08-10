
from __future__ import annotations

from datetime import date as date_type
from typing import Optional

from sqlalchemy import Date, Float, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class DemandPrediction(Base, TimestampMixin):
    __tablename__ = "demand_predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False, index=True)
    prediction_date: Mapped[date_type] = mapped_column(
        Date, nullable=False, index=True)

    predicted_orders: Mapped[int] = mapped_column(Integer, default=0)
    predicted_peak_hour: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True)  # 0-23
    top_predicted_items: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True)  # JSON list of {name, score}
    # 0-1, based on how much history was available
    confidence: Mapped[float] = mapped_column(Float, default=0.5)
    ai_narrative: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True)  # Ollama's plain-English summary

    restaurant: Mapped["Restaurant"] = relationship()
