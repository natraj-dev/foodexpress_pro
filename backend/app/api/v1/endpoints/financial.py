
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db.session import get_db
from app.models.order import Order, OrderStatus
from app.models.payment import WalletTransaction
from app.models.refund import Refund, RefundStatus
from app.models.restaurant import Restaurant
from app.models.user import User

router = APIRouter(prefix="/financial-dashboard", tags=["Financial Dashboard"])


@router.get("")
def financial_overview(days: int = Query(30, ge=7, le=180), user: User = Depends(require_admin), db: Session = Depends(get_db)):
    window_start = datetime.utcnow() - timedelta(days=days)

    orders = db.query(Order).filter(Order.created_at >=
                                    window_start, Order.status != OrderStatus.CANCELLED).all()
    gross_revenue = sum(o.total_amount for o in orders)
    total_tax = sum(o.tax_amount for o in orders)
    total_delivery_charges = sum(o.delivery_fee for o in orders)
    total_discounts = sum(o.discount_amount for o in orders)

    # MODULE 47: Restaurant Revenue -- top earners in the window
    restaurant_revenue: dict[int, float] = {}
    for o in orders:
        restaurant_revenue[o.restaurant_id] = restaurant_revenue.get(
            o.restaurant_id, 0.0) + o.total_amount
    top_restaurants = sorted(restaurant_revenue.items(),
                             key=lambda kv: kv[1], reverse=True)[:10]
    restaurant_breakdown = []
    for rid, revenue in top_restaurants:
        r = db.get(Restaurant, rid)
        restaurant_breakdown.append(
            {"restaurant_id": rid, "name": r.name if r else "Unknown", "revenue": round(revenue, 2)})

    # MODULE 47: Refund Reports
    refunds = db.query(Refund).filter(Refund.created_at >= window_start).all()
    refund_total = sum(
        r.amount for r in refunds if r.status == RefundStatus.PROCESSED)
    refund_pending = sum(
        r.amount for r in refunds if r.status == RefundStatus.REQUESTED)

    # MODULE 47: Wallet Transactions summary
    wallet_txns = db.query(WalletTransaction).filter(
        WalletTransaction.created_at >= window_start).all()
    wallet_credits = sum(t.amount for t in wallet_txns if t.amount > 0)
    wallet_debits = sum(-t.amount for t in wallet_txns if t.amount < 0)

    # Daily revenue trend
    daily = []
    for i in range(days - 1, -1, -1):
        day_start = (datetime.utcnow() - timedelta(days=i)
                     ).replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        revenue = (
            db.query(func.coalesce(func.sum(Order.total_amount), 0.0))
            .filter(Order.created_at >= day_start, Order.created_at < day_end, Order.status != OrderStatus.CANCELLED)
            .scalar()
            or 0.0
        )
        daily.append({"date": day_start.strftime("%Y-%m-%d"),
                     "revenue": round(float(revenue), 2)})

    return {
        "gross_revenue": round(gross_revenue, 2),
        "total_tax_collected": round(total_tax, 2),
        "total_delivery_charges": round(total_delivery_charges, 2),
        "total_discounts_given": round(total_discounts, 2),
        "net_platform_revenue": round(total_tax + total_delivery_charges, 2),
        "restaurant_revenue_breakdown": restaurant_breakdown,
        "refunds_processed": round(refund_total, 2),
        "refunds_pending": round(refund_pending, 2),
        "wallet_credits_issued": round(wallet_credits, 2),
        "wallet_debits": round(wallet_debits, 2),
        "daily_revenue_trend": daily,
    }
