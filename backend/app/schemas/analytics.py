from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from app.models.analytics import ReportType, ReportFormat


# ---------- MODULE 20-23: Role dashboards ----------
class CustomerDashboard(BaseModel):
    recent_orders: List[dict]
    favorite_restaurants: List[dict]
    wallet_balance: float
    unread_notifications: int
    loyalty_points: int


class RestaurantDashboard(BaseModel):
    todays_orders: int
    todays_revenue: float
    popular_items: List[dict]
    recent_reviews: List[dict]
    sales_last_7_days: List[dict]


class DeliveryDashboard(BaseModel):
    assigned_deliveries: int
    completed_deliveries: int
    total_earnings: float
    rating_avg: float
    performance_last_7_days: List[dict]


class AdminDashboard(BaseModel):
    total_customers: int
    total_restaurants: int
    total_delivery_partners: int
    total_orders: int
    platform_revenue: float
    live_orders: int
    pending_restaurant_approvals: int
    pending_delivery_partner_approvals: int


# ---------- MODULE 25: Reports & Analytics ----------
class ReportRequest(BaseModel):
    report_type: ReportType
    report_format: ReportFormat
    period_start: date
    period_end: date
    restaurant_id: Optional[int] = None  # optional scoping for restaurant-owner-generated reports


class ReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_type: ReportType
    report_format: ReportFormat
    period_start: date
    period_end: date
    file_path: str
    created_at: datetime


# ---------- MODULE 29: Business Intelligence ----------
class BusinessIntelligenceOut(BaseModel):
    revenue_trend: List[dict]         # [{date, revenue}]
    order_trend: List[dict]           # [{date, orders}]
    customer_growth: List[dict]       # [{date, new_customers}]
    peak_ordering_hours: List[dict]   # [{hour, order_count}]
    top_selling_foods: List[dict]     # [{food_item_id, name, total_orders}]
    delivery_performance: List[dict]  # [{date, avg_minutes}]
    restaurant_performance: List[dict]  # [{restaurant_id, name, revenue, orders}]
    customer_retention_rate: float


# ---------- MODULE 28: Audit Logs ----------
class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: Optional[int] = None
    category: str
    action: str
    details: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime
