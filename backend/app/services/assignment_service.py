
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.delivery import Delivery, DeliveryStatus
from app.models.delivery_ops import DeliveryEvent
from app.models.user import DeliveryPartner
from app.utils.geo import haversine_km


def _active_delivery_count(db: Session, partner_id: int) -> int:
    return (
        db.query(func.count(Delivery.id))
        .filter(
            Delivery.partner_id == partner_id,
            Delivery.status.in_(
                [DeliveryStatus.ASSIGNED, DeliveryStatus.PICKED_UP, DeliveryStatus.EN_ROUTE]),
        )
        .scalar()
        or 0
    )


def find_best_partner(db: Session, pickup_lat: float, pickup_lng: float, max_active_load: int = 3) -> Optional[DeliveryPartner]:
    """
    MODULE 34: Nearest Partner Detection + Delivery Load Balancing.
    Scores every available, verified, under-capacity partner on
    (distance_km + active_deliveries * 1.5km-equivalent-penalty) and returns the best one.
    """
    candidates = (
        db.query(DeliveryPartner)
        .filter(
            DeliveryPartner.is_available == True,  # noqa: E712
            DeliveryPartner.is_verified == True,  # noqa: E712
            DeliveryPartner.current_lat.isnot(None),
            DeliveryPartner.current_lng.isnot(None),
        )
        .all()
    )

    best_partner = None
    best_score = float("inf")
    for partner in candidates:
        active_load = _active_delivery_count(db, partner.id)
        if active_load >= max_active_load:
            continue
        distance = haversine_km(pickup_lat, pickup_lng,
                                partner.current_lat, partner.current_lng)
        # MODULE 34: Delivery Load Balancing penalty
        score = distance + (active_load * 1.5)
        if score < best_score:
            best_score = score
            best_partner = partner

    return best_partner


def auto_assign_delivery(db: Session, delivery: Delivery) -> Optional[DeliveryPartner]:
    """MODULE 34: Auto Assign Delivery Partner -- called when an order becomes READY_FOR_PICKUP."""
    if delivery.status != DeliveryStatus.UNASSIGNED:
        return None

    partner = find_best_partner(db, delivery.pickup_lat, delivery.pickup_lng)
    if not partner:
        return None

    delivery.partner_id = partner.id
    delivery.status = DeliveryStatus.ASSIGNED
    delivery.assigned_at = datetime.utcnow()
    db.add(
        DeliveryEvent(
            delivery_id=delivery.id,
            event_type="AUTO_ASSIGNED",
            latitude=partner.current_lat,
            longitude=partner.current_lng,
            note=f"Auto-assigned to partner #{partner.id} (distance-based, load-balanced).",
        )
    )
    return partner


def reassign_delivery(db: Session, delivery: Delivery, reason: str) -> Optional[DeliveryPartner]:
    """MODULE 34: Reassignment Support -- e.g. a partner cancels or goes unresponsive."""
    previous_partner_id = delivery.partner_id
    delivery.status = DeliveryStatus.UNASSIGNED
    delivery.partner_id = None
    delivery.reassignment_count += 1

    db.add(
        DeliveryEvent(
            delivery_id=delivery.id,
            event_type="REASSIGNMENT_REQUESTED",
            note=f"Unassigned from partner #{previous_partner_id}: {reason}",
        )
    )

    new_partner = auto_assign_delivery(db, delivery)
    if new_partner:
        db.add(
            DeliveryEvent(
                delivery_id=delivery.id,
                event_type="REASSIGNED",
                note=f"Reassigned to partner #{new_partner.id}.",
            )
        )
    return new_partner
