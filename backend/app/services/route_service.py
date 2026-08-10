
from __future__ import annotations

import json
from datetime import datetime
from typing import List, Tuple

from sqlalchemy.orm import Session

from app.models.delivery import Delivery, DeliveryStatus
from app.models.delivery_ops import RouteHistory
from app.utils.geo import haversine_km

BASE_SPEED_KMPH = 22.0


def traffic_factor_for(when: datetime) -> float:

    hour = when.hour
    if hour in (8, 9, 13, 18, 19, 20):  # breakfast/lunch/dinner rush
        return 1.35
    if hour in (11, 12, 17, 21):
        return 1.15
    return 1.0


def _next_waypoint(delivery: Delivery) -> Tuple[float, float, str]:
    if delivery.status == DeliveryStatus.ASSIGNED:
        return delivery.pickup_lat, delivery.pickup_lng, "PICKUP"
    return delivery.drop_lat, delivery.drop_lng, "DROP"


def optimize_route(db: Session, partner_id: int, start_lat: float, start_lng: float) -> dict:
    """
    MODULE 35: Fastest Route Calculation + Multiple Delivery Stops + ETA Calculation.
    Greedy nearest-neighbor ordering of the partner's active stops starting from
    their current position. Persists the result to Route_History.
    """
    active = (
        db.query(Delivery)
        .filter(Delivery.partner_id == partner_id, Delivery.status.in_([DeliveryStatus.ASSIGNED, DeliveryStatus.PICKED_UP, DeliveryStatus.EN_ROUTE]))
        .all()
    )
    if not active:
        return {"stops": [], "total_distance_km": 0.0, "total_estimated_minutes": 0, "traffic_factor": 1.0}

    remaining = list(active)
    current_lat, current_lng = start_lat, start_lng
    ordered_stops: List[dict] = []
    total_distance = 0.0

    while remaining:
        best_idx, best_dist, best_wp = None, float("inf"), None
        for idx, delivery in enumerate(remaining):
            wp_lat, wp_lng, wp_type = _next_waypoint(delivery)
            dist = haversine_km(current_lat, current_lng, wp_lat, wp_lng)
            if dist < best_dist:
                best_idx, best_dist, best_wp = idx, dist, (
                    wp_lat, wp_lng, wp_type)

        chosen = remaining.pop(best_idx)
        total_distance += best_dist
        current_lat, current_lng, wp_type = best_wp
        ordered_stops.append(
            {
                "delivery_id": chosen.id,
                "order_id": chosen.order_id,
                "stop_type": wp_type,
                "latitude": current_lat,
                "longitude": current_lng,
                "leg_distance_km": round(best_dist, 2),
            }
        )

    factor = traffic_factor_for(datetime.utcnow())
    total_minutes = int(
        round((total_distance / BASE_SPEED_KMPH) * 60 * factor))

    route = RouteHistory(
        partner_id=partner_id,
        ordered_stop_ids=json.dumps([s["delivery_id"] for s in ordered_stops]),
        total_distance_km=round(total_distance, 2),
        total_estimated_minutes=total_minutes,
        traffic_factor=factor,
    )
    db.add(route)

    return {
        "stops": ordered_stops,
        "total_distance_km": round(total_distance, 2),
        "total_estimated_minutes": total_minutes,
        "traffic_factor": factor,
    }
