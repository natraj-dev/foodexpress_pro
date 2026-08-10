
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import require_admin, require_customer
from app.models.audit import AuditCategory
from app.models.notification import NotificationType
from app.models.order import Order, OrderStatus
from app.models.payment import Wallet, WalletTransaction, WalletTransactionType
from app.models.refund import Refund, RefundStatus
from app.models.user import Customer, User
from app.db.session import get_db
from app.schemas.refund import RefundCreate, RefundDecision, RefundOut
from app.services.audit_service import log_action
from app.services.notification_service import notify

router = APIRouter(prefix="/refunds", tags=["Refunds & Cancellations"])


@router.post("", response_model=RefundOut, status_code=201)
def request_refund(payload: RefundCreate, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    order = db.get(Order, payload.order_id)
    if not order or order.customer_id != customer.id:
        raise HTTPException(status_code=404, detail="Order not found.")
    if order.refund:
        raise HTTPException(
            status_code=400, detail="A refund has already been requested for this order.")
    if not order.is_paid:
        raise HTTPException(
            status_code=400, detail="This order has no completed payment to refund.")

    refund = Refund(order_id=order.id, reason=payload.reason,
                    reason_note=payload.reason_note, amount=order.total_amount)
    db.add(refund)
    log_action(db, AuditCategory.PAYMENT, "REFUND_REQUESTED",
               user_id=user.id, details=order.order_number)
    db.commit()
    db.refresh(refund)
    return refund


@router.get("/my", response_model=List[RefundOut])
def my_refunds(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    return (
        db.query(Refund)
        .join(Order, Order.id == Refund.order_id)
        .filter(Order.customer_id == customer.id)
        .order_by(Refund.created_at.desc())
        .all()
    )


@router.get("", response_model=List[RefundOut])
def list_all_refunds(status_filter: Optional[RefundStatus] = Query(None, alias="status"), user: User = Depends(require_admin), db: Session = Depends(get_db)):
    query = db.query(Refund)
    if status_filter:
        query = query.filter(Refund.status == status_filter)
    return query.order_by(Refund.created_at.desc()).all()


@router.patch("/{refund_id}/decision", response_model=RefundOut)
def decide_refund(refund_id: int, payload: RefundDecision, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    refund = db.get(Refund, refund_id)
    if not refund:
        raise HTTPException(
            status_code=404, detail="Refund request not found.")

    refund.status = payload.status
    refund.admin_note = payload.admin_note
    refund.refunded_to = payload.refunded_to

    order = db.get(Order, refund.order_id)

    if payload.status == RefundStatus.PROCESSED and refund.refunded_to == "WALLET":
        wallet = db.query(Wallet).filter(
            Wallet.user_id == order.customer.user_id).first()
        if wallet:
            wallet.balance = round(wallet.balance + refund.amount, 2)
            db.add(
                WalletTransaction(
                    wallet_id=wallet.id,
                    type=WalletTransactionType.REFUND_CREDIT,
                    amount=refund.amount,
                    balance_after=wallet.balance,
                    description=f"Refund for order {order.order_number}",
                )
            )

    notify(
        db,
        order.customer.user_id,
        NotificationType.REFUND_UPDATE,
        "Refund update",
        f"Your refund for order {order.order_number} is now {payload.status.value.lower()}.",
        related_order_id=order.id,
    )
    log_action(db, AuditCategory.PAYMENT,
               f"REFUND_{payload.status.value}", user_id=user.id, details=order.order_number)
    db.commit()
    db.refresh(refund)
    return refund
