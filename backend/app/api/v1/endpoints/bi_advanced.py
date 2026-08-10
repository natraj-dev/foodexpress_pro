
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db.session import get_db
from app.models.order import Order, OrderStatus
from app.models.restaurant import Restaurant, RestaurantStatus
from app.models.user import User

router = APIRouter(prefix="/bi", tags=["Business Intelligence & AI Analytics"])


@router.get("/kpis")
def business_kpis(days: int = Query(30, ge=7, le=180), user: User = Depends(require_admin), db: Session = Depends(get_db)):
    window_start = datetime.utcnow() - timedelta(days=days)
    orders = db.query(Order).filter(Order.created_at >= window_start).all()
    completed = [o for o in orders if o.status == OrderStatus.DELIVERED]
    cancelled = [o for o in orders if o.status == OrderStatus.CANCELLED]

    total_orders = len(orders) or 1
    aov = sum(o.total_amount for o in completed) / \
        len(completed) if completed else 0.0
    fulfillment_rate = round((len(completed) / total_orders) * 100, 1)
    cancellation_rate = round((len(cancelled) / total_orders) * 100, 1)

    customer_totals: dict[int, float] = {}
    for o in completed:
        customer_totals[o.customer_id] = customer_totals.get(
            o.customer_id, 0.0) + o.total_amount
    avg_customer_ltv_window = round(sum(customer_totals.values(
    )) / len(customer_totals), 2) if customer_totals else 0.0

    return {
        "average_order_value": round(aov, 2),
        "order_fulfillment_rate_percent": fulfillment_rate,
        "cancellation_rate_percent": cancellation_rate,
        "avg_customer_spend_in_window": avg_customer_ltv_window,
        "total_orders_in_window": len(orders),
    }


@router.get("/customer-retention")
def customer_retention(months: int = Query(6, ge=1, le=12), user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 48: Customer Retention Analysis -- month-over-month repeat purchase cohorts."""
    today = datetime.utcnow()
    cohorts = []
    for i in range(months - 1, -1, -1):
        year = today.year
        month = today.month - i
        while month <= 0:
            month += 12
            year -= 1
        m_start = datetime(year, month, 1)
        m_end = datetime(
            year + 1, 1, 1) if month == 12 else datetime(year, month + 1, 1)

        orders = db.query(Order).filter(Order.created_at >= m_start,
                                        Order.created_at < m_end, Order.status != OrderStatus.CANCELLED).all()
        counts: dict[int, int] = {}
        for o in orders:
            counts[o.customer_id] = counts.get(o.customer_id, 0) + 1
        total_customers = len(counts) or 1
        repeat_customers = sum(1 for c in counts.values() if c > 1)
        cohorts.append({"month": m_start.strftime("%Y-%m"), "active_customers": len(counts), "repeat_customers": repeat_customers,
                       "retention_rate_percent": round((repeat_customers / total_customers) * 100, 1)})
    return cohorts


@router.get("/restaurant-growth")
def restaurant_growth(months: int = Query(6, ge=1, le=12), user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 48: Restaurant Growth Analysis -- new approved restaurants + revenue growth, per month."""
    today = datetime.utcnow()
    growth = []
    prev_revenue = None
    for i in range(months - 1, -1, -1):
        year = today.year
        month = today.month - i
        while month <= 0:
            month += 12
            year -= 1
        m_start = datetime(year, month, 1)
        m_end = datetime(
            year + 1, 1, 1) if month == 12 else datetime(year, month + 1, 1)

        new_restaurants = db.query(Restaurant).filter(Restaurant.status == RestaurantStatus.APPROVED,
                                                      Restaurant.created_at >= m_start, Restaurant.created_at < m_end).count()
        month_orders = db.query(Order).filter(Order.created_at >= m_start,
                                              Order.created_at < m_end, Order.status != OrderStatus.CANCELLED).all()
        revenue = sum(o.total_amount for o in month_orders)
        growth_pct = round(((revenue - prev_revenue) / prev_revenue)
                           * 100, 1) if prev_revenue else None
        growth.append({"month": m_start.strftime("%Y-%m"), "new_restaurants": new_restaurants,
                      "revenue": round(revenue, 2), "revenue_growth_percent": growth_pct})
        prev_revenue = revenue if revenue else prev_revenue
    return growth


@router.get("/revenue-forecast")
def revenue_forecast(weeks_ahead: int = Query(4, ge=1, le=12), user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """
    MODULE 48: Revenue Forecast -- simple linear trend projection over the last
    12 weeks of actuals. Transparent and explainable rather than a black-box model.
    """
    today = datetime.utcnow()
    weekly_actuals = []
    for i in range(11, -1, -1):
        week_start = today - timedelta(weeks=i + 1)
        week_end = today - timedelta(weeks=i)
        revenue = (
            db.query(Order)
            .filter(Order.created_at >= week_start, Order.created_at < week_end, Order.status != OrderStatus.CANCELLED)
            .all()
        )
        weekly_actuals.append(sum(o.total_amount for o in revenue))

    n = len(weekly_actuals)
    x_mean = (n - 1) / 2
    y_mean = sum(weekly_actuals) / n if n else 0
    numerator = sum((i - x_mean) * (y - y_mean)
                    for i, y in enumerate(weekly_actuals))
    denominator = sum((i - x_mean) ** 2 for i in range(n)) or 1
    slope = numerator / denominator
    intercept = y_mean - slope * x_mean

    forecast = []
    for i in range(weeks_ahead):
        week_index = n + i
        predicted = max(0.0, intercept + slope * week_index)
        forecast.append({"week": (today + timedelta(weeks=i + 1)
                                  ).strftime("%Y-%m-%d"), "predicted_revenue": round(predicted, 2)})

    return {"historical_weekly_revenue": [round(v, 2) for v in weekly_actuals], "forecast": forecast, "trend": "growing" if slope > 0 else "declining" if slope < 0 else "flat"}
