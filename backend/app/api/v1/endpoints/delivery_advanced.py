
from __future__ import annotations

import json
import random
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import require_admin, require_delivery_partner, require_restaurant_owner, get_current_active_user
from app.db.session import get_db
from app.models.audit import AuditCategory
from app.models.delivery import Delivery, DeliveryStatus
from app.models.delivery_ops import DeliveryEvent, RouteHistory
from app.models.order import Order, OrderStatus
from app.models.restaurant import Restaurant
from app.models.user import DeliveryPartner, RestaurantOwner, User, UserRole
from app.schemas.delivery import DeliveryOut
from app.services.assignment_service import auto_assign_delivery, reassign_delivery
from app.services.audit_service import log_action
from app.services.earnings_service import record_earning
from app.services.notification_service import notify_order_status
from app.services.route_service import optimize_route

router = APIRouter(tags=["Smart Delivery & Route Optimization"])


def _partner_profile(db: Session, user: User) -> DeliveryPartner:
    profile = db.query(DeliveryPartner).filter(
        DeliveryPartner.user_id == user.id).first()
    if not profile:
        raise HTTPException(
            status_code=404, detail="Delivery partner profile not found.")
    return profile


# ---------- MODULE 34: Smart assignment triggers ----------
@router.post("/deliveries/{delivery_id}/auto-assign", response_model=DeliveryOut)
def trigger_auto_assign(delivery_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    delivery = db.get(Delivery, delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found.")
    order = db.get(Order, delivery.order_id)
    if user.role != UserRole.ADMIN:
        owner = db.query(RestaurantOwner).filter(
            RestaurantOwner.user_id == user.id).first()
        restaurant = db.get(Restaurant, order.restaurant_id)
        if not owner or restaurant.owner_id != owner.id:
            raise HTTPException(
                status_code=403, detail="You do not manage this order's restaurant.")

    partner = auto_assign_delivery(db, delivery)
    if not partner:
        raise HTTPException(
            status_code=404, detail="No available delivery partners nearby right now.")
    log_action(db, AuditCategory.ORDER_ACTIVITY, "SMART_AUTO_ASSIGN",
               user_id=user.id, details=f"delivery#{delivery_id} -> partner#{partner.id}")
    db.commit()
    db.refresh(delivery)
    return delivery


@router.post("/deliveries/{delivery_id}/reassign", response_model=DeliveryOut)
def trigger_reassign(delivery_id: int, reason: str = "Manual reassignment", user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 34: Reassignment Support -- admin can pull a delivery from one partner and auto-find another."""
    delivery = db.get(Delivery, delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found.")
    if delivery.status == DeliveryStatus.DELIVERED:
        raise HTTPException(
            status_code=400, detail="This delivery is already completed.")

    new_partner = reassign_delivery(db, delivery, reason)
    log_action(db, AuditCategory.ADMIN_ACTION, "DELIVERY_REASSIGNED",
               user_id=user.id, details=f"delivery#{delivery_id}")
    db.commit()
    db.refresh(delivery)
    if not new_partner:
        return delivery  # still unassigned -- no partner was available; the record reflects that
    return delivery


# ---------- MODULE 35: Route optimization ----------
@router.get("/delivery-partners/me/optimized-route")
def get_my_optimized_route(user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    profile = _partner_profile(db, user)
    if profile.current_lat is None or profile.current_lng is None:
        raise HTTPException(
            status_code=400, detail="Share your live location first so a route can be calculated.")
    result = optimize_route(
        db, profile.id, profile.current_lat, profile.current_lng)
    db.commit()
    return result


@router.get("/delivery-partners/me/route-history")
def get_route_history(user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    profile = _partner_profile(db, user)
    rows = db.query(RouteHistory).filter(RouteHistory.partner_id == profile.id).order_by(
        RouteHistory.created_at.desc()).limit(20).all()
    return [
        {
            "id": r.id,
            "stop_delivery_ids": json.loads(r.ordered_stop_ids),
            "total_distance_km": r.total_distance_km,
            "total_estimated_minutes": r.total_estimated_minutes,
            "traffic_factor": r.traffic_factor,
            "created_at": r.created_at,
        }
        for r in rows
    ]


# ---------- MODULE 36: Delivery timeline & completion confirmation ----------
@router.get("/deliveries/{delivery_id}/timeline")
def get_delivery_timeline(delivery_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    delivery = db.get(Delivery, delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found.")
    order = db.get(Order, delivery.order_id)

    if user.role == UserRole.CUSTOMER and order.customer.user_id != user.id:
        raise HTTPException(
            status_code=403, detail="You do not have access to this delivery.")
    if user.role == UserRole.DELIVERY_PARTNER and (not delivery.partner or delivery.partner.user_id != user.id):
        raise HTTPException(
            status_code=403, detail="You do not have access to this delivery.")

    events = db.query(DeliveryEvent).filter(
        DeliveryEvent.delivery_id == delivery_id).order_by(DeliveryEvent.created_at).all()
    return [{"id": e.id, "event_type": e.event_type, "latitude": e.latitude, "longitude": e.longitude, "note": e.note, "created_at": e.created_at} for e in events]


@router.post("/deliveries/{delivery_id}/generate-otp")
def generate_delivery_otp(delivery_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """MODULE 36: Delivery Completion Confirmation -- customer generates a code to hand the rider on arrival."""
    delivery = db.get(Delivery, delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found.")
    order = db.get(Order, delivery.order_id)
    if order.customer.user_id != user.id:
        raise HTTPException(
            status_code=403, detail="You do not have access to this delivery.")

    otp = f"{random.randint(0, 9999):04d}"
    delivery.delivery_otp = otp
    db.commit()
    return {"otp": otp}
