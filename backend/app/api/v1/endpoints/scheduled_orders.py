
from __future__ import annotations

import json
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import require_customer
from app.db.session import get_db
from app.models.menu import FoodItem
from app.models.scheduled_order import ScheduledOrder, ScheduledOrderStatus
from app.models.user import Address, Customer, User
from app.schemas.scheduled_order import ScheduledOrderCreate, ScheduledOrderOut

router = APIRouter(prefix="/scheduled-orders", tags=["Scheduled Ordering"])


@router.post("", response_model=ScheduledOrderOut, status_code=201)
def create_scheduled_order(payload: ScheduledOrderCreate, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    if not customer:
        raise HTTPException(
            status_code=404, detail="Customer profile not found.")

    if payload.scheduled_for <= datetime.utcnow():
        raise HTTPException(
            status_code=400, detail="Scheduled time must be in the future.")

    address = db.query(Address).filter(
        Address.id == payload.delivery_address_id, Address.user_id == user.id).first()
    if not address:
        raise HTTPException(
            status_code=404, detail="Delivery address not found.")

    for item in payload.items:
        food_item = db.get(FoodItem, item.food_item_id)
        if not food_item or food_item.restaurant_id != payload.restaurant_id:
            raise HTTPException(
                status_code=400, detail="One or more items do not belong to this restaurant.")

    scheduled = ScheduledOrder(
        customer_id=customer.id,
        restaurant_id=payload.restaurant_id,
        delivery_address_id=payload.delivery_address_id,
        cart_snapshot=json.dumps([item.model_dump()
                                 for item in payload.items]),
        payment_method=payload.payment_method,
        special_instructions=payload.special_instructions,
        scheduled_for=payload.scheduled_for,
        recurrence=payload.recurrence,
        recurrence_end_date=payload.recurrence_end_date,
    )
    db.add(scheduled)
    db.commit()
    db.refresh(scheduled)
    return scheduled


@router.get("/my", response_model=List[ScheduledOrderOut])
def my_scheduled_orders(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    return (
        db.query(ScheduledOrder)
        .filter(ScheduledOrder.customer_id == customer.id)
        .order_by(ScheduledOrder.scheduled_for.desc())
        .all()
    )


@router.patch("/{scheduled_id}/cancel", response_model=ScheduledOrderOut)
def cancel_scheduled_order(scheduled_id: int, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    scheduled = db.query(ScheduledOrder).filter(
        ScheduledOrder.id == scheduled_id, ScheduledOrder.customer_id == customer.id).first()
    if not scheduled:
        raise HTTPException(
            status_code=404, detail="Scheduled order not found.")
    if scheduled.status != ScheduledOrderStatus.SCHEDULED:
        raise HTTPException(
            status_code=400, detail="Only pending scheduled orders can be cancelled.")
    scheduled.status = ScheduledOrderStatus.CANCELLED
    db.commit()
    db.refresh(scheduled)
    return scheduled
