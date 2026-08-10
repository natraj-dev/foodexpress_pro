
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import require_customer
from app.db.session import get_db
from app.models.referral import Referral, ReferralStatus
from app.models.user import Customer, User
from app.schemas.referral import MyReferralSummary
from app.services.referral_service import generate_referral_code

router = APIRouter(prefix="/referrals", tags=["Referral Program"])


@router.get("/my", response_model=MyReferralSummary)
def my_referral_summary(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    if not customer:
        raise HTTPException(
            status_code=404, detail="Customer profile not found.")

    if not customer.referral_code:
        customer.referral_code = generate_referral_code(db)
        db.commit()

    referrals = db.query(Referral).filter(
        Referral.referrer_user_id == user.id).all()
    rewarded = [r for r in referrals if r.status == ReferralStatus.REWARDED]

    return MyReferralSummary(
        referral_code=customer.referral_code,
        total_referred=len(referrals),
        total_rewarded=len(rewarded),
        total_earned=round(sum(r.reward_amount for r in rewarded), 2),
    )
