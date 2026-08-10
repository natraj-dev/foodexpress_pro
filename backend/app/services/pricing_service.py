
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models.coupon import Coupon, CouponType
from app.models.membership import CustomerMembership
from app.models.settings import PlatformSettings
from app.services.settings_service import get_settings_row
from app.utils.geo import haversine_km


@dataclass
class PriceBreakdown:
    subtotal: float
    discount_amount: float
    tax_amount: float
    delivery_fee: float
    total_amount: float
    distance_km: float
    membership_discount: float = 0.0


def validate_and_price_coupon(
    db: Session, coupon_code: Optional[str], subtotal: float, restaurant_id: int, customer_orders_used: int = 0, user_id: Optional[int] = None
) -> tuple[Optional[Coupon], float, Optional[str]]:
    """
    Returns (coupon_obj_or_None, discount_amount, error_message_or_None).
    Free-delivery and cashback coupons return discount_amount=0 here; their
    effect is applied elsewhere (delivery fee waiver / post-order wallet credit).
    """
    if not coupon_code:
        return None, 0.0, None

    coupon = db.query(Coupon).filter(
        Coupon.code == coupon_code.strip().upper()).first()
    if not coupon or not coupon.is_active:
        return None, 0.0, "Invalid or inactive coupon code."
    if coupon.scope.value == "RESTAURANT_SPECIFIC" and coupon.restaurant_id != restaurant_id:
        return None, 0.0, "This coupon is not valid for this restaurant."
    if coupon.assigned_to_user_id is not None and coupon.assigned_to_user_id != user_id:
        return None, 0.0, "This coupon is not available on your account."
    now = datetime.utcnow()
    if now < coupon.valid_from or now > coupon.valid_until:
        return None, 0.0, "This coupon has expired or is not yet active."
    if subtotal < coupon.min_order_value:
        return None, 0.0, f"Minimum order value for this coupon is Rs.{coupon.min_order_value:.2f}."
    if coupon.total_usage_limit is not None and coupon.times_used >= coupon.total_usage_limit:
        return None, 0.0, "This coupon has reached its total usage limit."
    if customer_orders_used >= coupon.usage_limit_per_user:
        return None, 0.0, "You have already used this coupon the maximum number of times."

    if coupon.coupon_type == CouponType.PERCENTAGE:
        discount = subtotal * (coupon.value / 100.0)
        if coupon.max_discount_amount:
            discount = min(discount, coupon.max_discount_amount)
    elif coupon.coupon_type == CouponType.FLAT:
        discount = min(coupon.value, subtotal)
    else:  # FREE_DELIVERY / CASHBACK -- applied outside the subtotal discount
        discount = 0.0

    return coupon, round(discount, 2), None


def compute_price_breakdown(
    db: Session,
    subtotal: float,
    restaurant_lat: float,
    restaurant_lng: float,
    customer_lat: float,
    customer_lng: float,
    coupon: Optional[Coupon] = None,
    coupon_discount: float = 0.0,
    membership: Optional[CustomerMembership] = None,
) -> PriceBreakdown:
    settings_row: PlatformSettings = get_settings_row(db)

    distance_km = haversine_km(
        restaurant_lat, restaurant_lng, customer_lat, customer_lng)
    delivery_fee = settings_row.delivery_base_fee + \
        (distance_km * settings_row.delivery_per_km_fee)

    if settings_row.free_delivery_above and subtotal >= settings_row.free_delivery_above:
        delivery_fee = 0.0
    if coupon and coupon.coupon_type == CouponType.FREE_DELIVERY:
        delivery_fee = 0.0

    # MODULE 42: Membership benefits (Free Delivery Benefits / Exclusive Discounts)
    membership_discount = 0.0
    if membership and membership.is_active:
        if membership.plan.free_delivery:
            delivery_fee = 0.0
        if membership.plan.discount_percent > 0:
            remaining_after_coupon = max(subtotal - coupon_discount, 0.0)
            membership_discount = round(
                remaining_after_coupon * (membership.plan.discount_percent / 100.0), 2)

    total_discount = round(coupon_discount + membership_discount, 2)
    tax_amount = round((subtotal - total_discount) *
                       (settings_row.tax_percent / 100.0), 2)
    delivery_fee = round(delivery_fee, 2)
    total_amount = round(subtotal - total_discount +
                         tax_amount + delivery_fee, 2)

    return PriceBreakdown(
        subtotal=round(subtotal, 2),
        discount_amount=total_discount,
        tax_amount=tax_amount,
        delivery_fee=delivery_fee,
        total_amount=total_amount,
        distance_km=distance_km,
        membership_discount=membership_discount,
    )
