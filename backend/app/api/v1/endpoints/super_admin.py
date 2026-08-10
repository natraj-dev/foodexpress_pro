
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db.session import get_db
from app.models.audit import AuditCategory
from app.models.delivery import Delivery, DeliveryStatus
from app.models.order import Order, OrderStatus
from app.models.refund import Refund, RefundStatus
from app.models.restaurant import Restaurant, RestaurantStatus
from app.models.support import SupportTicket, TicketStatus
from app.models.user import Customer, DeliveryPartner, User, UserRole
from app.schemas.restaurant import RestaurantOut
from app.services.audit_service import log_action
from app.services.monitoring_service import get_health_snapshot

router = APIRouter(prefix="/super-admin", tags=["Super Admin Control Center"])


@router.get("/restaurants", response_model=List[RestaurantOut])
def list_all_restaurants(status_filter: Optional[RestaurantStatus] = Query(None, alias="status"), user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 49: Manage Restaurants -- the full roster, not just the pending queue."""
    query = db.query(Restaurant)
    if status_filter:
        query = query.filter(Restaurant.status == status_filter)
    return query.order_by(Restaurant.created_at.desc()).all()


@router.patch("/restaurants/{restaurant_id}/suspend", response_model=RestaurantOut)
def suspend_restaurant(restaurant_id: int, reason: str = "Policy violation", user: User = Depends(require_admin), db: Session = Depends(get_db)):
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    restaurant.status = RestaurantStatus.SUSPENDED
    restaurant.rejection_reason = reason
    log_action(db, AuditCategory.ADMIN_ACTION, "RESTAURANT_SUSPENDED",
               user_id=user.id, details=restaurant.name)
    db.commit()
    db.refresh(restaurant)
    return restaurant


@router.patch("/restaurants/{restaurant_id}/reinstate", response_model=RestaurantOut)
def reinstate_restaurant(restaurant_id: int, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    if restaurant.status != RestaurantStatus.SUSPENDED:
        raise HTTPException(
            status_code=400, detail="This restaurant is not currently suspended.")
    restaurant.status = RestaurantStatus.APPROVED
    restaurant.rejection_reason = None
    log_action(db, AuditCategory.ADMIN_ACTION, "RESTAURANT_REINSTATED",
               user_id=user.id, details=restaurant.name)
    db.commit()
    db.refresh(restaurant)
    return restaurant


@router.get("/control-center")
def control_center_snapshot(user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 49: one screen summarizing everything that needs the admin's attention."""
    return {
        "pending_restaurant_approvals": db.query(Restaurant).filter(Restaurant.status == RestaurantStatus.PENDING_VERIFICATION).count(),
        "suspended_restaurants": db.query(Restaurant).filter(Restaurant.status == RestaurantStatus.SUSPENDED).count(),
        "pending_delivery_verifications": db.query(DeliveryPartner).filter(DeliveryPartner.is_verified == False).count(),  # noqa: E712
        "open_support_tickets": db.query(SupportTicket).filter(SupportTicket.status.in_([TicketStatus.OPEN, TicketStatus.IN_PROGRESS])).count(),
        "pending_refunds": db.query(Refund).filter(Refund.status == RefundStatus.REQUESTED).count(),
        "unassigned_deliveries": db.query(Delivery).filter(Delivery.status == DeliveryStatus.UNASSIGNED).count(),
        "total_customers": db.query(Customer).count(),
        "total_active_restaurants": db.query(Restaurant).filter(Restaurant.status == RestaurantStatus.APPROVED).count(),
        "live_orders": db.query(Order).filter(Order.status.in_([OrderStatus.PLACED, OrderStatus.ACCEPTED, OrderStatus.COOKING, OrderStatus.READY_FOR_PICKUP, OrderStatus.OUT_FOR_DELIVERY])).count(),
        "system_health": get_health_snapshot(db),
    }
