
from __future__ import annotations

from datetime import datetime

from sqlalchemy.orm import Session

from app.models.delivery import Delivery
from app.models.earnings import DeliveryEarning
from app.services.route_service import traffic_factor_for

BASE_FARE = 25.0
PER_KM_RATE = 6.0
PEAK_HOUR_BONUS = 15.0


def record_earning(db: Session, delivery: Delivery) -> DeliveryEarning:
    """MODULE 41: Daily/Weekly Earnings, Incentives, Bonus Calculation."""
    now = datetime.utcnow()
    distance_bonus = round(delivery.distance_km * PER_KM_RATE, 2)
    peak_bonus = PEAK_HOUR_BONUS if traffic_factor_for(now) > 1.2 else 0.0
    total = round(BASE_FARE + distance_bonus + peak_bonus, 2)

    earning = DeliveryEarning(
        partner_id=delivery.partner_id,
        delivery_id=delivery.id,
        earning_date=now.date(),
        base_amount=BASE_FARE,
        distance_bonus=distance_bonus,
        peak_hour_incentive=peak_bonus,
        total_amount=total,
    )
    db.add(earning)
    return earning
