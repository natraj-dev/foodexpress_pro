
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import require_admin, require_delivery_partner
from app.db.session import get_db
from app.models.earnings import DeliveryEarning
from app.models.user import DeliveryPartner, User
from app.schemas.earnings import DeliveryEarningOut, EarningsSummary
from app.utils.order_number import generate_transaction_ref

router = APIRouter(prefix="/earnings", tags=["Delivery Earnings"])


def _partner_profile(db: Session, user: User) -> DeliveryPartner:
    profile = db.query(DeliveryPartner).filter(
        DeliveryPartner.user_id == user.id).first()
    if not profile:
        raise HTTPException(
            status_code=404, detail="Delivery partner profile not found.")
    return profile


@router.get("/my-summary", response_model=EarningsSummary)
def my_earnings_summary(user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    profile = _partner_profile(db, user)
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    def total_since(since: date) -> float:
        return db.query(func.coalesce(func.sum(DeliveryEarning.total_amount), 0.0)).filter(
            DeliveryEarning.partner_id == profile.id, DeliveryEarning.earning_date >= since
        ).scalar() or 0.0

    unpaid = db.query(func.coalesce(func.sum(DeliveryEarning.total_amount), 0.0)).filter(
        DeliveryEarning.partner_id == profile.id, DeliveryEarning.is_paid_out == False  # noqa: E712
    ).scalar() or 0.0

    daily = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        total = db.query(func.coalesce(func.sum(DeliveryEarning.total_amount), 0.0)).filter(
            DeliveryEarning.partner_id == profile.id, DeliveryEarning.earning_date == day
        ).scalar() or 0.0
        daily.append({"date": day.isoformat(),
                     "total": round(float(total), 2)})

    return EarningsSummary(
        today_total=round(float(total_since(today)), 2),
        week_total=round(float(total_since(week_start)), 2),
        month_total=round(float(total_since(month_start)), 2),
        unpaid_total=round(float(unpaid), 2),
        daily_breakdown=daily,
    )


@router.get("/my-history", response_model=List[DeliveryEarningOut])
def my_earnings_history(user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    profile = _partner_profile(db, user)
    return db.query(DeliveryEarning).filter(DeliveryEarning.partner_id == profile.id).order_by(DeliveryEarning.earning_date.desc()).limit(200).all()


# ---------- Admin: payout processing ----------
@router.post("/admin/payout/{partner_id}")
def process_payout(partner_id: int, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 41: Payment History -- marks all unpaid earnings for a partner as paid out."""
    unpaid = db.query(DeliveryEarning).filter(DeliveryEarning.partner_id == partner_id, DeliveryEarning.is_paid_out == False).all()  # noqa: E712
    if not unpaid:
        raise HTTPException(
            status_code=400, detail="No unpaid earnings for this partner.")
    batch_ref = generate_transaction_ref("PAYOUT")
    total = 0.0
    for earning in unpaid:
        earning.is_paid_out = True
        earning.payout_batch_ref = batch_ref
        total += earning.total_amount
    db.commit()
    return {"batch_ref": batch_ref, "partner_id": partner_id, "items_paid": len(unpaid), "total_amount": round(total, 2)}
