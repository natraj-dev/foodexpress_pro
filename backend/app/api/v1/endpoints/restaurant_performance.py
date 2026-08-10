
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import require_restaurant_owner
from app.db.session import get_db
from app.models.order import Order, OrderStatus
from app.models.restaurant import Restaurant
from app.models.user import RestaurantOwner, User, UserRole

router = APIRouter(
    prefix="/restaurants/{restaurant_id}/performance", tags=["Restaurant Performance"])


def _authorize_restaurant(db: Session, restaurant_id: int, user: User) -> Restaurant:
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    if user.role != UserRole.ADMIN:
        owner = db.query(RestaurantOwner).filter(
            RestaurantOwner.user_id == user.id).first()
        if not owner or restaurant.owner_id != owner.id:
            raise HTTPException(
                status_code=403, detail="You do not manage this restaurant.")
    return restaurant


def _revenue_since(db: Session, restaurant_id: int, since: datetime) -> float:
    return (
        db.query(func.coalesce(func.sum(Order.total_amount), 0.0))
        .filter(Order.restaurant_id == restaurant_id, Order.created_at >= since, Order.status != OrderStatus.CANCELLED)
        .scalar()
        or 0.0
    )


@router.get("")
def performance_overview(restaurant_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    _authorize_restaurant(db, restaurant_id, user)
    today_start = datetime.utcnow().replace(
        hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())
    month_start = today_start.replace(day=1)

    daily_sales = _revenue_since(db, restaurant_id, today_start)
    weekly_revenue = _revenue_since(db, restaurant_id, week_start)
    monthly_revenue = _revenue_since(db, restaurant_id, month_start)

    restaurant = db.get(Restaurant, restaurant_id)
    popular_dishes = sorted(restaurant.food_items,
                            key=lambda i: i.total_orders, reverse=True)[:8]

    # MODULE 37: Customer Growth -- distinct customers ordering from this restaurant, month over month
    growth = []
    for i in range(5, -1, -1):
        year = today_start.year
        month = today_start.month - i
        while month <= 0:
            month += 12
            year -= 1
        m_start = datetime(year, month, 1)
        m_end = datetime(
            year + 1, 1, 1) if month == 12 else datetime(year, month + 1, 1)
        count = (
            db.query(func.count(func.distinct(Order.customer_id)))
            .filter(Order.restaurant_id == restaurant_id, Order.created_at >= m_start, Order.created_at < m_end)
            .scalar()
            or 0
        )
        growth.append({"month": m_start.strftime(
            "%Y-%m"), "unique_customers": count})

    return {
        "daily_sales": round(float(daily_sales), 2),
        "weekly_revenue": round(float(weekly_revenue), 2),
        "monthly_revenue": round(float(monthly_revenue), 2),
        "popular_dishes": [{"id": d.id, "name": d.name, "total_orders": d.total_orders, "avg_rating": d.avg_rating} for d in popular_dishes],
        "customer_growth": growth,
    }
