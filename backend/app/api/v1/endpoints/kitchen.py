
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import require_restaurant_owner
from app.models.audit import AuditCategory
from app.models.delivery import Delivery, DeliveryStatus
from app.models.order import Order, OrderStatus
from app.models.restaurant import Restaurant
from app.models.user import RestaurantOwner, User, UserRole
from app.db.session import get_db
from app.schemas.order import OrderOut, OrderStatusUpdate
from app.services.audit_service import log_action
from app.services.assignment_service import auto_assign_delivery
from app.services.notification_service import notify_order_status

router = APIRouter(prefix="/kitchen", tags=["Kitchen Order Management"])

# Valid forward transitions a restaurant/kitchen can make.
KITCHEN_TRANSITIONS = {
    OrderStatus.PLACED: {OrderStatus.ACCEPTED, OrderStatus.REJECTED},
    OrderStatus.ACCEPTED: {OrderStatus.COOKING},
    OrderStatus.COOKING: {OrderStatus.READY_FOR_PICKUP},
}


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


@router.get("/restaurants/{restaurant_id}/orders", response_model=List[OrderOut])
def kitchen_dashboard(restaurant_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    """MODULE 9: Kitchen Dashboard -- all orders currently requiring kitchen attention."""
    _authorize_restaurant(db, restaurant_id, user)
    active_statuses = [OrderStatus.PLACED, OrderStatus.ACCEPTED,
                       OrderStatus.COOKING, OrderStatus.READY_FOR_PICKUP]
    return (
        db.query(Order)
        .filter(Order.restaurant_id == restaurant_id, Order.status.in_(active_statuses))
        .order_by(Order.created_at.asc())
        .all()
    )


@router.patch("/orders/{order_id}/status", response_model=OrderOut)
def update_kitchen_status(order_id: int, payload: OrderStatusUpdate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    _authorize_restaurant(db, order.restaurant_id, user)

    allowed = KITCHEN_TRANSITIONS.get(order.status, set())
    if payload.status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot move order from {order.status.value} to {payload.status.value}.",
        )

    order.status = payload.status
    if payload.status == OrderStatus.REJECTED:
        order.rejection_reason = payload.reason or "Rejected by restaurant."
        # rejected orders terminate the order lifecycle
        order.status = OrderStatus.CANCELLED
        order.cancellation_reason = order.rejection_reason
        if order.is_paid:
            from app.models.refund import Refund, RefundReason, RefundStatus
            db.add(
                Refund(
                    order_id=order.id,
                    reason=RefundReason.OTHER,
                    reason_note=order.rejection_reason,
                    status=RefundStatus.REQUESTED,
                    amount=order.total_amount,
                )
            )
        notify_order_status(db, order.customer.user_id,
                            order.id, order.order_number, "REJECTED")
    elif payload.status == OrderStatus.READY_FOR_PICKUP:
        # MODULE 34: Smart Delivery Assignment -- auto-assign the nearest available,
        # load-balanced partner the moment food is ready. Falls back to the manual
        # "available deliveries" feed (MODULE 10) if nobody is free right now.
        delivery = db.query(Delivery).filter(
            Delivery.order_id == order.id).first()
        if delivery and delivery.status == DeliveryStatus.UNASSIGNED:
            auto_assign_delivery(db, delivery)
        notify_order_status(db, order.customer.user_id,
                            order.id, order.order_number, payload.status.value)
    else:
        notify_order_status(db, order.customer.user_id,
                            order.id, order.order_number, payload.status.value)

    log_action(db, AuditCategory.ORDER_ACTIVITY,
               f"KITCHEN_{payload.status.value}", user_id=user.id, details=order.order_number)
    db.commit()
    db.refresh(order)
    return order
