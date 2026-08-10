
from __future__ import annotations

import json
import logging
from datetime import date, datetime, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.coupon import Coupon, CouponTrigger, CouponType
from app.models.delivery import Delivery, DeliveryStatus
from app.models.marketing import CampaignSegment, CampaignStatus, MarketingCampaign
from app.models.menu import AddOn, FoodItem
from app.models.notification import NotificationType
from app.models.order import Cart, Order, OrderItem, OrderStatus
from app.models.restaurant import Restaurant, RestaurantStatus
from app.models.scheduled_order import RecurrenceType, ScheduledOrder, ScheduledOrderStatus
from app.models.user import Address, Customer, DeliveryPartner, RestaurantOwner, User, UserRole
from app.services.notification_service import notify
from app.services.pricing_service import compute_price_breakdown
from app.services.membership_service import get_active_membership
from app.utils.order_number import generate_order_number

logger = logging.getLogger("foodexpress.scheduler")
scheduler = AsyncIOScheduler()


# =========================================================================
# MODULE 31 - Scheduled Food Ordering
# =========================================================================
def _place_order_from_snapshot(db: Session, scheduled: ScheduledOrder) -> Order:
    """Mirrors the MODULE 8 checkout flow for a background-processed scheduled order."""
    restaurant = db.get(Restaurant, scheduled.restaurant_id)
    address = db.get(Address, scheduled.delivery_address_id)
    customer = db.get(Customer, scheduled.customer_id)
    if not restaurant or restaurant.status != RestaurantStatus.APPROVED:
        raise ValueError("Restaurant is no longer available.")
    if not address or not customer:
        raise ValueError("Address or customer no longer exists.")

    items = json.loads(scheduled.cart_snapshot)
    subtotal = 0.0
    order_items_data = []
    for entry in items:
        food_item = db.get(FoodItem, entry["food_item_id"])
        if not food_item or not food_item.is_available:
            raise ValueError(
                f"Item '{food_item.name if food_item else entry['food_item_id']}' is no longer available.")
        add_on_ids = entry.get("selected_add_on_ids") or []
        add_ons = db.query(AddOn).filter(AddOn.id.in_(
            add_on_ids)).all() if add_on_ids else []
        add_ons_price = sum(a.price for a in add_ons)
        line_total = round((food_item.price + add_ons_price)
                           * entry["quantity"], 2)
        subtotal += line_total
        order_items_data.append(
            dict(
                food_item_id=food_item.id,
                food_item_name=food_item.name,
                unit_price=food_item.price,
                quantity=entry["quantity"],
                add_ons_price=round(add_ons_price, 2),
                selected_add_on_names=", ".join(
                    a.name for a in add_ons) if add_ons else None,
                line_total=line_total,
            )
        )
        food_item.total_orders += entry["quantity"]

    membership = get_active_membership(db, customer.id)
    breakdown = compute_price_breakdown(
        db, subtotal, restaurant.latitude, restaurant.longitude, address.latitude, address.longitude, None, 0.0, membership
    )

    order = Order(
        order_number=generate_order_number(),
        customer_id=customer.id,
        restaurant_id=restaurant.id,
        delivery_address_id=address.id,
        status=OrderStatus.PLACED,
        subtotal=breakdown.subtotal,
        tax_amount=breakdown.tax_amount,
        delivery_fee=breakdown.delivery_fee,
        discount_amount=breakdown.discount_amount,
        total_amount=breakdown.total_amount,
        payment_method=scheduled.payment_method,
        is_paid=(scheduled.payment_method != "COD"),
        special_instructions=scheduled.special_instructions,
        estimated_delivery_minutes=max(
            10, int(round(breakdown.distance_km * 3)) + 20),
    )
    db.add(order)
    db.flush()

    for data in order_items_data:
        db.add(OrderItem(order_id=order.id, **data))

    db.add(
        Delivery(
            order_id=order.id,
            status=DeliveryStatus.UNASSIGNED,
            pickup_lat=restaurant.latitude,
            pickup_lng=restaurant.longitude,
            drop_lat=address.latitude,
            drop_lng=address.longitude,
            distance_km=breakdown.distance_km,
            estimated_minutes=order.estimated_delivery_minutes,
        )
    )

    notify(
        db, customer.user_id, NotificationType.ORDER_CONFIRMED, "Scheduled order placed",
        f"Your scheduled order {order.order_number} has been placed automatically.", related_order_id=order.id,
    )
    return order


def _schedule_next_occurrence(db: Session, scheduled: ScheduledOrder) -> None:
    if scheduled.recurrence == RecurrenceType.NONE:
        return
    delta = timedelta(
        days=1) if scheduled.recurrence == RecurrenceType.DAILY else timedelta(weeks=1)
    next_time = scheduled.scheduled_for + delta
    if scheduled.recurrence_end_date and next_time > scheduled.recurrence_end_date:
        return
    db.add(
        ScheduledOrder(
            customer_id=scheduled.customer_id,
            restaurant_id=scheduled.restaurant_id,
            delivery_address_id=scheduled.delivery_address_id,
            cart_snapshot=scheduled.cart_snapshot,
            payment_method=scheduled.payment_method,
            special_instructions=scheduled.special_instructions,
            scheduled_for=next_time,
            recurrence=scheduled.recurrence,
            recurrence_end_date=scheduled.recurrence_end_date,
        )
    )


async def process_due_scheduled_orders() -> None:
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        due = db.query(ScheduledOrder).filter(ScheduledOrder.status ==
                                              ScheduledOrderStatus.SCHEDULED, ScheduledOrder.scheduled_for <= now).all()
        for scheduled in due:
            scheduled.status = ScheduledOrderStatus.PROCESSING
            db.flush()
            try:
                order = _place_order_from_snapshot(db, scheduled)
                scheduled.status = ScheduledOrderStatus.PLACED
                scheduled.created_order_id = order.id
                scheduled.last_processed_at = now
                _schedule_next_occurrence(db, scheduled)
            except Exception as exc:  # noqa: BLE001
                scheduled.status = ScheduledOrderStatus.FAILED
                scheduled.failure_reason = str(exc)[:255]
                logger.warning("Scheduled order #%s failed: %s",
                               scheduled.id, exc)
            db.commit()

        # MODULE 31: Order Reminder -- notify 30 minutes before a scheduled order fires.
        reminder_window_end = now + timedelta(minutes=30)
        upcoming = (
            db.query(ScheduledOrder)
            .filter(
                ScheduledOrder.status == ScheduledOrderStatus.SCHEDULED,
                ScheduledOrder.reminder_sent == False,  # noqa: E712
                ScheduledOrder.scheduled_for <= reminder_window_end,
                ScheduledOrder.scheduled_for > now,
            )
            .all()
        )
        for scheduled in upcoming:
            customer = db.get(Customer, scheduled.customer_id)
            if customer:
                notify(
                    db, customer.user_id, NotificationType.SYSTEM, "Upcoming scheduled order",
                    f"Your scheduled order will be placed at {scheduled.scheduled_for.strftime('%H:%M')}.",
                )
            scheduled.reminder_sent = True
        db.commit()
    finally:
        db.close()


# =========================================================================
# MODULE 43 - Birthday Coupons
# =========================================================================
async def issue_birthday_coupons() -> None:
    db = SessionLocal()
    try:
        today = date.today()
        customers = db.query(Customer).filter(
            Customer.birthday_month == today.month, Customer.birthday_day == today.day).all()
        for customer in customers:
            recent_cutoff = datetime.utcnow() - timedelta(days=300)
            already_issued = (
                db.query(Coupon)
                .filter(Coupon.assigned_to_user_id == customer.user_id, Coupon.trigger == CouponTrigger.BIRTHDAY, Coupon.created_at >= recent_cutoff)
                .first()
            )
            if already_issued:
                continue

            code = f"BDAY{customer.user_id}{today.year}"
            coupon = Coupon(
                code=code,
                description="Happy Birthday! A gift from FoodExpress Pro.",
                trigger=CouponTrigger.BIRTHDAY,
                assigned_to_user_id=customer.user_id,
                coupon_type=CouponType.PERCENTAGE,
                value=20.0,
                max_discount_amount=150.0,
                min_order_value=199.0,
                valid_until=datetime.utcnow() + timedelta(days=7),
                usage_limit_per_user=1,
            )
            db.add(coupon)
            notify(
                db, customer.user_id, NotificationType.PROMOTIONAL, "🎉 Happy Birthday!",
                f"Enjoy 20% off (up to Rs.150) on us today. Use code {code} within 7 days.",
            )
        db.commit()
    finally:
        db.close()


# =========================================================================
# MODULE 46 - Scheduled Marketing Campaign dispatch
# =========================================================================
def _segment_users(db: Session, segment: CampaignSegment) -> list[User]:
    query = db.query(User).filter(User.is_active == True)  # noqa: E712
    if segment == CampaignSegment.CUSTOMERS:
        query = query.filter(User.role == UserRole.CUSTOMER)
    elif segment == CampaignSegment.RESTAURANT_OWNERS:
        query = query.filter(User.role == UserRole.RESTAURANT_OWNER)
    elif segment == CampaignSegment.DELIVERY_PARTNERS:
        query = query.filter(User.role == UserRole.DELIVERY_PARTNER)
    elif segment == CampaignSegment.INACTIVE_CUSTOMERS:
        cutoff = datetime.utcnow() - timedelta(days=30)
        active_customer_ids = (
            db.query(Order.customer_id).filter(
                Order.created_at >= cutoff).distinct().subquery()
        )
        query = query.join(Customer, Customer.user_id == User.id).filter(
            User.role == UserRole.CUSTOMER, ~Customer.id.in_(active_customer_ids))
    return query.all()


def dispatch_campaign(db: Session, campaign: MarketingCampaign) -> int:
    users = _segment_users(db, campaign.target_segment)
    for u in users:
        notify(db, u.id, NotificationType.PROMOTIONAL,
               campaign.title, campaign.message)
    campaign.status = CampaignStatus.SENT
    campaign.sent_at = datetime.utcnow()
    campaign.recipient_count = len(users)
    return len(users)


async def dispatch_scheduled_campaigns() -> None:
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        due = db.query(MarketingCampaign).filter(MarketingCampaign.status ==
                                                 CampaignStatus.SCHEDULED, MarketingCampaign.scheduled_at <= now).all()
        for campaign in due:
            dispatch_campaign(db, campaign)
        db.commit()
    finally:
        db.close()


# =========================================================================
# MODULE 38 - Daily AI Demand Predictions
# =========================================================================
async def generate_daily_demand_predictions() -> None:
    from app.services.forecast_service import generate_prediction

    db = SessionLocal()
    try:
        tomorrow = date.today() + timedelta(days=1)
        restaurants = db.query(Restaurant).filter(
            Restaurant.status == RestaurantStatus.APPROVED).all()
        for restaurant in restaurants:
            try:
                await generate_prediction(db, restaurant.id, tomorrow)
            except Exception as exc:  # noqa: BLE001
                logger.warning(
                    "Demand prediction failed for restaurant #%s: %s", restaurant.id, exc)
        db.commit()
    finally:
        db.close()


def start_scheduler() -> None:
    scheduler.add_job(process_due_scheduled_orders, "interval", minutes=1,
                      id="process_due_scheduled_orders", replace_existing=True)
    scheduler.add_job(dispatch_scheduled_campaigns, "interval", minutes=1,
                      id="dispatch_scheduled_campaigns", replace_existing=True)
    scheduler.add_job(issue_birthday_coupons, "cron", hour=6,
                      minute=0, id="issue_birthday_coupons", replace_existing=True)
    scheduler.add_job(generate_daily_demand_predictions, "cron", hour=2,
                      minute=0, id="generate_daily_demand_predictions", replace_existing=True)
    if not scheduler.running:
        scheduler.start()
        logger.info(
            "Background scheduler started (scheduled orders, campaigns, birthday coupons, demand forecasts).")
