
from __future__ import annotations

import enum
from datetime import date as date_type
from typing import Optional

from sqlalchemy import Date, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class ReportType(str, enum.Enum):
    SALES = "SALES"
    RESTAURANT = "RESTAURANT"
    DELIVERY = "DELIVERY"
    CUSTOMER = "CUSTOMER"
    INVENTORY = "INVENTORY"


class ReportFormat(str, enum.Enum):
    PDF = "PDF"
    EXCEL = "EXCEL"
    CSV = "CSV"


class Report(Base, TimestampMixin):
    """Records every export generated via MODULE 25, so users can re-download past reports."""
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    generated_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False)
    report_type: Mapped[ReportType] = mapped_column(
        Enum(ReportType), nullable=False)
    report_format: Mapped[ReportFormat] = mapped_column(
        Enum(ReportFormat), nullable=False)
    period_start: Mapped[date_type] = mapped_column(Date, nullable=False)
    period_end: Mapped[date_type] = mapped_column(Date, nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)


class BusinessAnalyticsSnapshot(Base, TimestampMixin):
    """
    MODULE 29 - daily rollup used to make the BI dashboard fast (revenue, growth, trends,
    peak hours, top foods, retention) without recomputing across the full orders table every request.
    """
    __tablename__ = "business_analytics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    snapshot_date: Mapped[date_type] = mapped_column(
        Date, nullable=False, unique=True, index=True)

    total_revenue: Mapped[float] = mapped_column(Float, default=0.0)
    total_orders: Mapped[int] = mapped_column(Integer, default=0)
    new_customers: Mapped[int] = mapped_column(Integer, default=0)
    active_restaurants: Mapped[int] = mapped_column(Integer, default=0)
    active_delivery_partners: Mapped[int] = mapped_column(Integer, default=0)
    avg_delivery_minutes: Mapped[float] = mapped_column(Float, default=0.0)
    peak_hour: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True)  # 0-23
    top_food_item_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("food_items.id"), nullable=True)
    repeat_customer_rate: Mapped[float] = mapped_column(Float, default=0.0)
