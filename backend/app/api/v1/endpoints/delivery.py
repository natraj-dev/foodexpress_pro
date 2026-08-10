
from __future__ import annotations

from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, require_admin, require_delivery_partner
from app.models.audit import AuditCategory
from app.models.delivery import Delivery, DeliveryStatus
from app.models.delivery_ops import DeliveryEvent
from app.models.order import Order, OrderStatus
from app.models.payment import Wallet, WalletTransaction, WalletTransactionType
from app.models.review import Review
from app.models.user import DeliveryPartner, User, UserRole
from app.db.session import get_db
from app.schemas.delivery import DeliveryOut, DeliveryStatusUpdate, LocationUpdate
from app.schemas.user import DeliveryPartnerOut, DeliveryPartnerUpdate
from app.services.audit_service import log_action
from app.services.earnings_service import record_earning
from app.services.notification_service import notify_order_status
from app.services.settings_service import get_settings_row
from app.utils.geo import haversine_km

router = APIRouter(tags=["Delivery & Tracking"])


def _partner_profile(db: Session, user: User) -> DeliveryPartner:
    profile = db.query(DeliveryPartner).filter(
        DeliveryPartner.user_id == user.id).first()
    if not profile:
        raise HTTPException(
            status_code=404, detail="Delivery partner profile not found.")
    return profile


# ---------- MODULE 10: Partner self-service profile ----------
@router.get("/delivery-partners/me", response_model=DeliveryPartnerOut)
def get_my_partner_profile(user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    return _partner_profile(db, user)


@router.put("/delivery-partners/me", response_model=DeliveryPartnerOut)
def update_my_partner_profile(payload: DeliveryPartnerUpdate, user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    profile = _partner_profile(db, user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile


@router.patch("/delivery-partners/me/availability", response_model=DeliveryPartnerOut)
def toggle_availability(user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    profile = _partner_profile(db, user)
    if not profile.is_verified:
        raise HTTPException(
            status_code=403, detail="Your delivery partner profile is pending verification.")
    profile.is_available = not profile.is_available
    db.commit()
    db.refresh(profile)
    return profile


@router.patch("/delivery-partners/me/location", response_model=DeliveryPartnerOut)
def update_my_location(payload: LocationUpdate, user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    profile = _partner_profile(db, user)
    profile.current_lat = payload.latitude
    profile.current_lng = payload.longitude

    active_delivery = (
        db.query(Delivery)
        .filter(Delivery.partner_id == profile.id, Delivery.status.in_([DeliveryStatus.ASSIGNED, DeliveryStatus.PICKED_UP, DeliveryStatus.EN_ROUTE]))
        .first()
    )
    if active_delivery:
        active_delivery.current_lat = payload.latitude
        active_delivery.current_lng = payload.longitude
        remaining_km = haversine_km(
            payload.latitude, payload.longitude, active_delivery.drop_lat, active_delivery.drop_lng)
        active_delivery.estimated_minutes = max(
            2, int(round((remaining_km / 22.0) * 60)))

    db.commit()
    db.refresh(profile)
    return profile


@router.get("/delivery-partners/available-deliveries", response_model=List[DeliveryOut])
def available_deliveries(user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    """MODULE 10: Deliveries ready for a partner to accept (order is ready and no partner assigned yet)."""
    profile = _partner_profile(db, user)
    if not profile.is_available:
        return []
    return (
        db.query(Delivery)
        .join(Order, Order.id == Delivery.order_id)
        .filter(Delivery.status == DeliveryStatus.UNASSIGNED, Order.status == OrderStatus.READY_FOR_PICKUP)
        .all()
    )


@router.get("/delivery-partners/my-deliveries", response_model=List[DeliveryOut])
def my_deliveries(user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    """MODULE 10 & 21: Assigned Deliveries / Completed Deliveries."""
    profile = _partner_profile(db, user)
    return db.query(Delivery).filter(Delivery.partner_id == profile.id).order_by(Delivery.created_at.desc()).all()


# ---------- MODULE 10: Assignment & status progression ----------
@router.post("/deliveries/{delivery_id}/accept", response_model=DeliveryOut)
def accept_delivery(delivery_id: int, user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    profile = _partner_profile(db, user)
    if not profile.is_verified or not profile.is_available:
        raise HTTPException(
            status_code=403, detail="You must be verified and available to accept deliveries.")

    delivery = db.get(Delivery, delivery_id)
    if not delivery or delivery.status != DeliveryStatus.UNASSIGNED:
        raise HTTPException(
            status_code=400, detail="This delivery is no longer available.")

    delivery.partner_id = profile.id
    delivery.status = DeliveryStatus.ASSIGNED
    delivery.assigned_at = datetime.utcnow()
    profile.is_available = False  # busy until this delivery completes

    db.add(DeliveryEvent(delivery_id=delivery.id, event_type="ASSIGNED", latitude=profile.current_lat,
           longitude=profile.current_lng, note=f"Accepted by partner #{profile.id}"))
    log_action(db, AuditCategory.ORDER_ACTIVITY, "DELIVERY_ASSIGNED",
               user_id=user.id, details=f"delivery#{delivery_id}")
    db.commit()
    db.refresh(delivery)
    return delivery


@router.patch("/deliveries/{delivery_id}/status", response_model=DeliveryOut)
def update_delivery_status(delivery_id: int, payload: DeliveryStatusUpdate, user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    profile = _partner_profile(db, user)
    delivery = db.get(Delivery, delivery_id)
    if not delivery or delivery.partner_id != profile.id:
        raise HTTPException(status_code=404, detail="Delivery not found.")

    order = db.get(Order, delivery.order_id)

    valid_transitions = {
        DeliveryStatus.ASSIGNED: {DeliveryStatus.PICKED_UP, DeliveryStatus.FAILED},
        DeliveryStatus.PICKED_UP: {DeliveryStatus.EN_ROUTE, DeliveryStatus.FAILED},
        DeliveryStatus.EN_ROUTE: {DeliveryStatus.DELIVERED, DeliveryStatus.FAILED},
    }
    if payload.status not in valid_transitions.get(delivery.status, set()):
        raise HTTPException(
            status_code=400, detail=f"Cannot move delivery from {delivery.status.value} to {payload.status.value}.")

    # MODULE 36: Delivery Completion Confirmation -- if the customer generated an OTP, it must match.
    if payload.status == DeliveryStatus.DELIVERED and delivery.delivery_otp:
        if not payload.otp or payload.otp != delivery.delivery_otp:
            raise HTTPException(
                status_code=400, detail="Incorrect delivery OTP. Ask the customer for their confirmation code.")

    delivery.status = payload.status

    if payload.status == DeliveryStatus.PICKED_UP:
        delivery.picked_up_at = datetime.utcnow()
        order.status = OrderStatus.OUT_FOR_DELIVERY
        db.add(DeliveryEvent(delivery_id=delivery.id, event_type="PICKED_UP",
               latitude=profile.current_lat, longitude=profile.current_lng))
        notify_order_status(db, order.customer.user_id,
                            order.id, order.order_number, "OUT_FOR_DELIVERY")

    elif payload.status == DeliveryStatus.DELIVERED:
        delivery.delivered_at = datetime.utcnow()
        order.status = OrderStatus.DELIVERED
        if order.payment_method == "COD":
            order.is_paid = True
        profile.is_available = True
        profile.total_deliveries += 1
        db.add(DeliveryEvent(delivery_id=delivery.id, event_type="DELIVERED",
               latitude=delivery.current_lat, longitude=delivery.current_lng))

        # MODULE 41: record the rider's earning for this completed delivery
        record_earning(db, delivery)

        # MODULE 13: Cashback on successful delivery
        settings_row = get_settings_row(db)
        if settings_row.cashback_percent > 0:
            cashback = round(order.total_amount *
                             (settings_row.cashback_percent / 100.0), 2)
            wallet = db.query(Wallet).filter(
                Wallet.user_id == order.customer.user_id).first()
            if wallet and cashback > 0:
                wallet.balance = round(wallet.balance + cashback, 2)
                db.add(
                    WalletTransaction(
                        wallet_id=wallet.id,
                        type=WalletTransactionType.CASHBACK,
                        amount=cashback,
                        balance_after=wallet.balance,
                        description=f"Cashback for order {order.order_number}",
                    )
                )
        notify_order_status(db, order.customer.user_id,
                            order.id, order.order_number, "DELIVERED")

    elif payload.status == DeliveryStatus.FAILED:
        order.status = OrderStatus.CANCELLED
        order.cancellation_reason = "Delivery could not be completed."
        profile.is_available = True
        db.add(DeliveryEvent(delivery_id=delivery.id, event_type="FAILED"))

    log_action(db, AuditCategory.ORDER_ACTIVITY,
               f"DELIVERY_{payload.status.value}", user_id=user.id, details=order.order_number)
    db.commit()
    db.refresh(delivery)
    return delivery


# ---------- MODULE 11: Live Order Tracking (customer-facing) ----------
@router.get("/orders/{order_id}/tracking", response_model=DeliveryOut)
def track_order(order_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    if user.role == UserRole.CUSTOMER and order.customer.user_id != user.id:
        raise HTTPException(
            status_code=403, detail="You do not have access to this order.")

    delivery = db.query(Delivery).filter(Delivery.order_id == order_id).first()
    if not delivery:
        raise HTTPException(
            status_code=404, detail="Tracking not available for this order yet.")
    return delivery


# ---------- MODULE 10: Admin verification ----------
@router.get("/delivery-partners/admin/pending", response_model=List[DeliveryPartnerOut])
def list_pending_partners(user: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(DeliveryPartner).filter(DeliveryPartner.is_verified == False).all()  # noqa: E712


@router.patch("/delivery-partners/{partner_id}/verify", response_model=DeliveryPartnerOut)
def verify_partner(partner_id: int, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    partner = db.get(DeliveryPartner, partner_id)
    if not partner:
        raise HTTPException(
            status_code=404, detail="Delivery partner not found.")
    partner.is_verified = True
    log_action(db, AuditCategory.ADMIN_ACTION, "DELIVERY_PARTNER_VERIFIED",
               user_id=user.id, details=str(partner_id))
    db.commit()
    db.refresh(partner)
    return partner
