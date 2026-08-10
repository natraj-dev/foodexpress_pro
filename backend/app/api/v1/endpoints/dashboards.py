
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, require_admin, require_customer, require_delivery_partner, require_restaurant_owner
from app.models.delivery import Delivery, DeliveryStatus
from app.models.order import Order, OrderStatus
from app.models.payment import Wallet
from app.models.notification import Notification
from app.models.restaurant import Restaurant, RestaurantStatus
from app.models.review import Review
from app.models.user import Customer, DeliveryPartner, RestaurantOwner, User, UserRole
from app.db.session import get_db
from app.schemas.analytics import AdminDashboard, CustomerDashboard, DeliveryDashboard, RestaurantDashboard

router = APIRouter(prefix="/dashboard", tags=["Dashboards"])


@router.get("/customer", response_model=CustomerDashboard)
def customer_dashboard(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    if not customer:
        raise HTTPException(
            status_code=404, detail="Customer profile not found.")

    recent_orders = db.query(Order).filter(Order.customer_id == customer.id).order_by(
        Order.created_at.desc()).limit(5).all()
    favorite_restaurants = [
        {"id": f.restaurant.id, "name": f.restaurant.name, "avg_rating": f.restaurant.avg_rating} for f in customer.favorites[:5]
    ]
    wallet = db.query(Wallet).filter(Wallet.user_id == user.id).first()
    unread = db.query(Notification).filter(Notification.user_id == user.id, Notification.is_read == False).count()  # noqa: E712

    return CustomerDashboard(
        recent_orders=[
            {"id": o.id, "order_number": o.order_number, "status": o.status.value,
                "total_amount": o.total_amount, "created_at": o.created_at.isoformat()}
            for o in recent_orders
        ],
        favorite_restaurants=favorite_restaurants,
        wallet_balance=wallet.balance if wallet else 0.0,
        unread_notifications=unread,
        loyalty_points=customer.loyalty_points,
    )


@router.get("/restaurant/{restaurant_id}", response_model=RestaurantDashboard)
def restaurant_dashboard(restaurant_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    if user.role != UserRole.ADMIN:
        owner = db.query(RestaurantOwner).filter(
            RestaurantOwner.user_id == user.id).first()
        if not owner or restaurant.owner_id != owner.id:
            raise HTTPException(
                status_code=403, detail="You do not manage this restaurant.")

    today_start = datetime.utcnow().replace(
        hour=0, minute=0, second=0, microsecond=0)
    todays_orders_q = db.query(Order).filter(
        Order.restaurant_id == restaurant_id, Order.created_at >= today_start)
    todays_orders = todays_orders_q.count()
    todays_revenue = todays_orders_q.filter(Order.status != OrderStatus.CANCELLED).with_entities(
        func.coalesce(func.sum(Order.total_amount), 0.0)).scalar()

    popular_items = sorted(restaurant.food_items,
                           key=lambda i: i.total_orders, reverse=True)[:5]
    recent_reviews = db.query(Review).filter(Review.restaurant_id == restaurant_id).order_by(
        Review.created_at.desc()).limit(5).all()

    sales_last_7_days = []
    for i in range(6, -1, -1):
        day_start = today_start - timedelta(days=i)
        day_end = day_start + timedelta(days=1)
        revenue = (
            db.query(func.coalesce(func.sum(Order.total_amount), 0.0))
            .filter(Order.restaurant_id == restaurant_id, Order.created_at >= day_start, Order.created_at < day_end, Order.status != OrderStatus.CANCELLED)
            .scalar()
        )
        sales_last_7_days.append({"date": day_start.strftime(
            "%Y-%m-%d"), "revenue": round(float(revenue), 2)})

    return RestaurantDashboard(
        todays_orders=todays_orders,
        todays_revenue=round(float(todays_revenue), 2),
        popular_items=[{"id": i.id, "name": i.name,
                        "total_orders": i.total_orders} for i in popular_items],
        recent_reviews=[{"id": r.id, "restaurant_rating": r.restaurant_rating,
                         "comment": r.comment} for r in recent_reviews],
        sales_last_7_days=sales_last_7_days,
    )


@router.get("/delivery", response_model=DeliveryDashboard)
def delivery_dashboard(user: User = Depends(require_delivery_partner), db: Session = Depends(get_db)):
    profile = db.query(DeliveryPartner).filter(
        DeliveryPartner.user_id == user.id).first()
    if not profile:
        raise HTTPException(
            status_code=404, detail="Delivery partner profile not found.")

    assigned = db.query(Delivery).filter(Delivery.partner_id == profile.id, Delivery.status.in_(
        [DeliveryStatus.ASSIGNED, DeliveryStatus.PICKED_UP, DeliveryStatus.EN_ROUTE])).count()
    completed = db.query(Delivery).filter(
        Delivery.partner_id == profile.id, Delivery.status == DeliveryStatus.DELIVERED).count()

    # MODULE 21: Delivery Earnings -- flat per-delivery rate as a transparent, deterministic payout model.
    per_delivery_earning = 35.0
    total_earnings = round(completed * per_delivery_earning, 2)

    today_start = datetime.utcnow().replace(
        hour=0, minute=0, second=0, microsecond=0)
    performance_last_7_days = []
    for i in range(6, -1, -1):
        day_start = today_start - timedelta(days=i)
        day_end = day_start + timedelta(days=1)
        count = (
            db.query(Delivery)
            .filter(Delivery.partner_id == profile.id, Delivery.status == DeliveryStatus.DELIVERED, Delivery.delivered_at >= day_start, Delivery.delivered_at < day_end)
            .count()
        )
        performance_last_7_days.append(
            {"date": day_start.strftime("%Y-%m-%d"), "deliveries": count})

    return DeliveryDashboard(
        assigned_deliveries=assigned,
        completed_deliveries=completed,
        total_earnings=total_earnings,
        rating_avg=profile.rating_avg,
        performance_last_7_days=performance_last_7_days,
    )


@router.get("/admin", response_model=AdminDashboard)
def admin_dashboard(user: User = Depends(require_admin), db: Session = Depends(get_db)):
    total_customers = db.query(Customer).count()
    total_restaurants = db.query(Restaurant).filter(
        Restaurant.status == RestaurantStatus.APPROVED).count()
    total_delivery_partners = db.query(DeliveryPartner).count()
    total_orders = db.query(Order).count()
    platform_revenue = db.query(func.coalesce(func.sum(Order.total_amount), 0.0)).filter(
        Order.status != OrderStatus.CANCELLED).scalar()
    live_orders = db.query(Order).filter(
        Order.status.in_([OrderStatus.PLACED, OrderStatus.ACCEPTED, OrderStatus.COOKING,
                         OrderStatus.READY_FOR_PICKUP, OrderStatus.OUT_FOR_DELIVERY])
    ).count()
    pending_restaurants = db.query(Restaurant).filter(
        Restaurant.status == RestaurantStatus.PENDING_VERIFICATION).count()
    pending_partners = db.query(DeliveryPartner).filter(DeliveryPartner.is_verified == False).count()  # noqa: E712

    return AdminDashboard(
        total_customers=total_customers,
        total_restaurants=total_restaurants,
        total_delivery_partners=total_delivery_partners,
        total_orders=total_orders,
        platform_revenue=round(float(platform_revenue), 2),
        live_orders=live_orders,
        pending_restaurant_approvals=pending_restaurants,
        pending_delivery_partner_approvals=pending_partners,
    )
