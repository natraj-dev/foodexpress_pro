
from __future__ import annotations

from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import require_admin, require_customer
from app.models.membership import CustomerMembership, MembershipPlan
from app.models.notification import NotificationType
from app.models.payment import Wallet, WalletTransaction, WalletTransactionType
from app.models.user import Customer, User
from app.db.session import get_db
from app.schemas.membership import (
    CustomerMembershipOut,
    MembershipPlanCreate,
    MembershipPlanOut,
    MembershipPlanUpdate,
    MembershipSubscribeRequest,
)
from app.services.notification_service import notify

router = APIRouter(prefix="/memberships", tags=["Membership Plans"])


@router.get("/plans", response_model=List[MembershipPlanOut])
def list_plans(db: Session = Depends(get_db)):
    return db.query(MembershipPlan).filter(MembershipPlan.is_active == True).all()  # noqa: E712


@router.post("/plans", response_model=MembershipPlanOut, status_code=201)
def create_plan(payload: MembershipPlanCreate, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    existing = db.query(MembershipPlan).filter(
        MembershipPlan.tier == payload.tier).first()
    if existing:
        raise HTTPException(
            status_code=400, detail=f"A plan for tier {payload.tier.value} already exists -- edit it instead.")
    plan = MembershipPlan(**payload.model_dump())
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


@router.put("/plans/{plan_id}", response_model=MembershipPlanOut)
def update_plan(plan_id: int, payload: MembershipPlanUpdate, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    plan = db.get(MembershipPlan, plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(plan, field, value)
    db.commit()
    db.refresh(plan)
    return plan


@router.get("/my", response_model=Optional[CustomerMembershipOut])
def my_membership(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    membership = db.query(CustomerMembership).filter(CustomerMembership.customer_id == customer.id, CustomerMembership.is_active == True).first()  # noqa: E712
    if membership and membership.expires_at < datetime.utcnow():
        membership.is_active = False
        db.commit()
        return None
    return membership


@router.post("/subscribe", response_model=CustomerMembershipOut, status_code=201)
def subscribe(payload: MembershipSubscribeRequest, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    plan = db.get(MembershipPlan, payload.plan_id)
    if not plan or not plan.is_active:
        raise HTTPException(
            status_code=404, detail="Membership plan not found.")

    if payload.payment_method == "WALLET":
        wallet = db.query(Wallet).filter(Wallet.user_id == user.id).first()
        if not wallet or wallet.balance < plan.price:
            raise HTTPException(
                status_code=400, detail="Insufficient wallet balance for this plan.")
        wallet.balance = round(wallet.balance - plan.price, 2)
        db.add(WalletTransaction(wallet_id=wallet.id, type=WalletTransactionType.ORDER_PAYMENT, amount=-
               plan.price, balance_after=wallet.balance, description=f"{plan.tier.value} membership subscription"))

    existing = db.query(CustomerMembership).filter(
        CustomerMembership.customer_id == customer.id).first()
    expires_at = datetime.utcnow() + timedelta(days=plan.duration_days)
    if existing:
        existing.plan_id = plan.id
        existing.started_at = datetime.utcnow()
        existing.expires_at = expires_at
        existing.is_active = True
        existing.auto_renew = payload.auto_renew
        membership = existing
    else:
        membership = CustomerMembership(
            customer_id=customer.id, plan_id=plan.id, expires_at=expires_at, auto_renew=payload.auto_renew)
        db.add(membership)

    notify(db, user.id, NotificationType.SYSTEM,
           f"Welcome to {plan.tier.value}!", f"Your {plan.tier.value} membership is active until {expires_at.strftime('%d %b %Y')}.")
    db.commit()
    db.refresh(membership)
    return membership


@router.delete("/my", status_code=204)
def cancel_membership(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    membership = db.query(CustomerMembership).filter(
        CustomerMembership.customer_id == customer.id).first()
    if membership:
        membership.auto_renew = False
        membership.is_active = False
        db.commit()
    return None
