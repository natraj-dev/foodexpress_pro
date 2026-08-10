
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.models.delivery import Delivery, DeliveryStatus
from app.models.menu import FoodItem
from app.models.order import Order, OrderStatus
from app.models.restaurant import Restaurant
from app.models.user import Customer, User
from app.db.session import get_db
from app.schemas.analytics import BusinessIntelligenceOut

router = APIRouter(prefix="/analytics", tags=["Business Intelligence"])


@router.get("/business-intelligence", response_model=BusinessIntelligenceOut)
def business_intelligence(days: int = Query(30, ge=7, le=180), user: User = Depends(require_admin), db: Session = Depends(get_db)):
    today_start = datetime.utcnow().replace(
        hour=0, minute=0, second=0, microsecond=0)
    window_start = today_start - timedelta(days=days - 1)

    orders = db.query(Order).filter(Order.created_at >= window_start).all()
    customers = db.query(Customer).join(User, User.id == Customer.user_id).filter(
        User.created_at >= window_start).all()

    # ---- Revenue & order trend (daily buckets) ----
    revenue_by_day: dict[str, float] = {}
    orders_by_day: dict[str, int] = {}
    hour_counts: dict[int, int] = {h: 0 for h in range(24)}
    food_totals: dict[int, int] = {}
    food_names: dict[int, str] = {}
    customer_order_counts: dict[int, int] = {}

    for o in orders:
        day_key = o.created_at.strftime("%Y-%m-%d")
        orders_by_day[day_key] = orders_by_day.get(day_key, 0) + 1
        if o.status != OrderStatus.CANCELLED:
            revenue_by_day[day_key] = revenue_by_day.get(
                day_key, 0.0) + o.total_amount
        hour_counts[o.created_at.hour] += 1
        customer_order_counts[o.customer_id] = customer_order_counts.get(
            o.customer_id, 0) + 1
        for item in o.items:
            food_totals[item.food_item_id] = food_totals.get(
                item.food_item_id, 0) + item.quantity
            food_names[item.food_item_id] = item.food_item_name

    # ---- Customer growth (daily new signups) ----
    growth_by_day: dict[str, int] = {}
    for c in customers:
        day_key = c.user.created_at.strftime("%Y-%m-%d")
        growth_by_day[day_key] = growth_by_day.get(day_key, 0) + 1

    date_labels = [(window_start + timedelta(days=i)).strftime("%Y-%m-%d")
                   for i in range(days)]
    revenue_trend = [{"date": d, "revenue": round(
        revenue_by_day.get(d, 0.0), 2)} for d in date_labels]
    order_trend = [
        {"date": d, "orders": orders_by_day.get(d, 0)} for d in date_labels]
    customer_growth = [
        {"date": d, "new_customers": growth_by_day.get(d, 0)} for d in date_labels]

    peak_ordering_hours = [
        {"hour": h, "order_count": hour_counts[h]} for h in range(24)]

    top_food_ids = sorted(food_totals.items(),
                          key=lambda kv: kv[1], reverse=True)[:10]
    top_selling_foods = [{"food_item_id": fid, "name": food_names.get(
        fid, "Unknown"), "total_orders": qty} for fid, qty in top_food_ids]

    # ---- Delivery performance (avg minutes from assignment to delivery, per day) ----
    deliveries = (
        db.query(Delivery)
        .filter(Delivery.status == DeliveryStatus.DELIVERED, Delivery.delivered_at >= window_start, Delivery.picked_up_at.isnot(None))
        .all()
    )
    minutes_by_day: dict[str, list[float]] = {}
    for d in deliveries:
        if d.delivered_at and d.picked_up_at:
            minutes = (d.delivered_at - d.picked_up_at).total_seconds() / 60.0
            day_key = d.delivered_at.strftime("%Y-%m-%d")
            minutes_by_day.setdefault(day_key, []).append(minutes)
    delivery_performance = [
        {"date": d, "avg_minutes": round(
            sum(v) / len(v), 1) if (v := minutes_by_day.get(d)) else 0}
        for d in date_labels
    ]

    # ---- Restaurant performance ----
    restaurant_revenue: dict[int, float] = {}
    restaurant_orders: dict[int, int] = {}
    for o in orders:
        if o.status != OrderStatus.CANCELLED:
            restaurant_revenue[o.restaurant_id] = restaurant_revenue.get(
                o.restaurant_id, 0.0) + o.total_amount
            restaurant_orders[o.restaurant_id] = restaurant_orders.get(
                o.restaurant_id, 0) + 1

    top_restaurant_ids = sorted(
        restaurant_revenue.items(), key=lambda kv: kv[1], reverse=True)[:10]
    restaurant_performance = []
    for rid, revenue in top_restaurant_ids:
        r = db.get(Restaurant, rid)
        restaurant_performance.append(
            {"restaurant_id": rid, "name": r.name if r else "Unknown", "revenue": round(
                revenue, 2), "orders": restaurant_orders.get(rid, 0)}
        )

    # ---- Customer retention: share of ordering customers in-window who ordered more than once ----
    repeat_customers = sum(
        1 for count in customer_order_counts.values() if count > 1)
    total_ordering_customers = len(customer_order_counts) or 1
    retention_rate = round(
        (repeat_customers / total_ordering_customers) * 100, 1)

    return BusinessIntelligenceOut(
        revenue_trend=revenue_trend,
        order_trend=order_trend,
        customer_growth=customer_growth,
        peak_ordering_hours=peak_ordering_hours,
        top_selling_foods=top_selling_foods,
        delivery_performance=delivery_performance,
        restaurant_performance=restaurant_performance,
        customer_retention_rate=retention_rate,
    )
