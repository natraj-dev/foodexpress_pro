
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.models.audit import AuditCategory
from app.models.payment import Payment, PaymentMethod, PaymentStatus, Wallet, WalletTransaction, WalletTransactionType
from app.models.user import Customer, User
from app.db.session import get_db
from app.schemas.payment import WalletOut, WalletRechargeRequest, WalletTransactionOut
from app.services.audit_service import log_action
from app.services.notification_service import notify
from app.models.notification import NotificationType
from app.utils.order_number import generate_transaction_ref

router = APIRouter(prefix="/wallet", tags=["Wallet & Rewards"])


def _get_wallet(db: Session, user: User) -> Wallet:
    wallet = db.query(Wallet).filter(Wallet.user_id == user.id).first()
    if not wallet:
        wallet = Wallet(user_id=user.id, balance=0.0)
        db.add(wallet)
        db.commit()
        db.refresh(wallet)
    return wallet


@router.get("", response_model=WalletOut)
def get_wallet(user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    return _get_wallet(db, user)


@router.get("/transactions", response_model=List[WalletTransactionOut])
def list_transactions(user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    wallet = _get_wallet(db, user)
    return (
        db.query(WalletTransaction)
        .filter(WalletTransaction.wallet_id == wallet.id)
        .order_by(WalletTransaction.created_at.desc())
        .all()
    )


@router.post("/recharge", response_model=WalletOut)
def recharge_wallet(payload: WalletRechargeRequest, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """MODULE 13: Wallet Recharge (mock payment gateway -- always succeeds in this environment)."""
    wallet = _get_wallet(db, user)
    wallet.balance = round(wallet.balance + payload.amount, 2)
    db.add(
        WalletTransaction(
            wallet_id=wallet.id,
            type=WalletTransactionType.RECHARGE,
            amount=payload.amount,
            balance_after=wallet.balance,
            description=f"Wallet recharge via {payload.method.value}",
        )
    )
    notify(db, user.id, NotificationType.WALLET_UPDATE, "Wallet recharged",
           f"Rs.{payload.amount:.2f} added to your wallet.")
    log_action(db, AuditCategory.PAYMENT, "WALLET_RECHARGE",
               user_id=user.id, details=str(payload.amount))
    db.commit()
    db.refresh(wallet)
    return wallet


@router.post("/redeem-points", response_model=WalletOut)
def redeem_loyalty_points(points: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """MODULE 13: Reward Points -- redeem loyalty points into wallet balance (1 point = Rs.1)."""
    if points <= 0:
        raise HTTPException(
            status_code=400, detail="Points must be greater than zero.")
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    if not customer or customer.loyalty_points < points:
        raise HTTPException(
            status_code=400, detail="Insufficient loyalty points.")

    customer.loyalty_points -= points
    wallet = _get_wallet(db, user)
    wallet.balance = round(wallet.balance + points, 2)
    db.add(
        WalletTransaction(
            wallet_id=wallet.id,
            type=WalletTransactionType.REWARD_POINTS_REDEEM,
            amount=float(points),
            balance_after=wallet.balance,
            description=f"Redeemed {points} loyalty points",
        )
    )
    db.commit()
    db.refresh(wallet)
    return wallet
