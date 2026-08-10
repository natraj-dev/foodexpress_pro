
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, require_admin, require_customer
from app.models.order import Order
from app.models.payment import Payment
from app.models.restaurant import Restaurant
from app.models.user import Customer, RestaurantOwner, User, UserRole
from app.db.session import get_db
from app.schemas.payment import PaymentOut

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.get("/my-history", response_model=List[PaymentOut])
def my_payment_history(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    if not customer:
        raise HTTPException(
            status_code=404, detail="Customer profile not found.")
    return (
        db.query(Payment)
        .join(Order, Order.id == Payment.order_id)
        .filter(Order.customer_id == customer.id)
        .order_by(Payment.created_at.desc())
        .all()
    )


@router.get("/order/{order_id}", response_model=PaymentOut)
def get_payment_for_order(order_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")

    if user.role == UserRole.CUSTOMER:
        customer = db.query(Customer).filter(
            Customer.user_id == user.id).first()
        if not customer or order.customer_id != customer.id:
            raise HTTPException(
                status_code=403, detail="You do not have access to this order.")
    elif user.role == UserRole.RESTAURANT_OWNER:
        owner = db.query(RestaurantOwner).filter(
            RestaurantOwner.user_id == user.id).first()
        restaurant = db.get(Restaurant, order.restaurant_id)
        if not owner or not restaurant or restaurant.owner_id != owner.id:
            raise HTTPException(
                status_code=403, detail="You do not have access to this order.")
    elif user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=403, detail="You do not have access to this order.")

    payment = db.query(Payment).filter(Payment.order_id == order_id).first()
    if not payment:
        raise HTTPException(
            status_code=404, detail="No payment found for this order.")
    return payment


@router.get("/admin/all", response_model=List[PaymentOut])
def list_all_payments(user: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(Payment).order_by(Payment.created_at.desc()).limit(500).all()
