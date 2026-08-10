
from __future__ import annotations

import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, require_customer
from app.models.audit import AuditCategory
from app.models.coupon import Coupon
from app.models.delivery import Delivery, DeliveryStatus
from app.models.inventory import Ingredient, InventoryMovement, StockMovementType
from app.models.menu import AddOn, FoodItem, FoodItemIngredient
from app.models.notification import NotificationType
from app.models.order import Cart, CartItem, Order, OrderItem, OrderStatus
from app.models.payment import Payment, PaymentMethod, PaymentStatus, Wallet, WalletTransaction, WalletTransactionType
from app.models.restaurant import Restaurant
from app.models.user import Address, Customer, RestaurantOwner, User, UserRole
from app.db.session import get_db
from app.schemas.order import CheckoutRequest, OrderOut, OrderStatusUpdate, OrderSummary
from app.services.audit_service import log_action
from app.services.notification_service import notify, notify_order_status
from app.services.pricing_service import compute_price_breakdown, validate_and_price_coupon
from app.services.membership_service import get_active_membership
from app.services.referral_service import maybe_reward_referral_on_first_order
from app.utils.order_number import generate_order_number, generate_transaction_ref

router = APIRouter(prefix="/orders", tags=["Orders"])


def _customer_profile(db: Session, user: User) -> Customer:
    profile = db.query(Customer).filter(Customer.user_id == user.id).first()
    if not profile:
        raise HTTPException(
            status_code=404, detail="Customer profile not found.")
    return profile


def _authorize_order_access(db: Session, order: Order, user: User) -> None:
    if user.role == UserRole.ADMIN:
        return
    if user.role == UserRole.CUSTOMER:
        customer = db.query(Customer).filter(
            Customer.user_id == user.id).first()
        if customer and order.customer_id == customer.id:
            return
    if user.role == UserRole.RESTAURANT_OWNER:
        owner = db.query(RestaurantOwner).filter(
            RestaurantOwner.user_id == user.id).first()
        restaurant = db.get(Restaurant, order.restaurant_id)
        if owner and restaurant and restaurant.owner_id == owner.id:
            return
    if user.role == UserRole.DELIVERY_PARTNER:
        if order.delivery and order.delivery.partner and order.delivery.partner.user_id == user.id:
            return
    raise HTTPException(
        status_code=403, detail="You do not have access to this order.")


@router.post("/checkout", response_model=OrderOut, status_code=201)
def checkout(payload: CheckoutRequest, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer_profile(db, user)
    cart = db.query(Cart).filter(Cart.customer_id == customer.id).first()
    if not cart or not cart.items or not cart.restaurant_id:
        raise HTTPException(status_code=400, detail="Your cart is empty.")

    restaurant = db.get(Restaurant, cart.restaurant_id)
    if not restaurant or restaurant.status.value != "APPROVED":
        raise HTTPException(
            status_code=400, detail="This restaurant is currently unavailable.")
    if not restaurant.is_open_now:
        raise HTTPException(
            status_code=400, detail="This restaurant is currently closed.")

    address = db.query(Address).filter(
        Address.id == payload.delivery_address_id, Address.user_id == user.id).first()
    if not address:
        raise HTTPException(
            status_code=404, detail="Delivery address not found.")

    try:
        method = PaymentMethod(payload.payment_method.upper())
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payment method.")

    # ---- Build order items & subtotal from cart snapshot ----
    subtotal = 0.0
    order_items_data = []
    for ci in cart.items:
        food_item = db.get(FoodItem, ci.food_item_id)
        if not food_item or not food_item.is_available:
            raise HTTPException(
                status_code=400, detail=f"'{ci.food_item.name if ci.food_item else 'An item'}' is no longer available. Please update your cart.")
        add_on_ids = json.loads(
            ci.selected_add_on_ids) if ci.selected_add_on_ids else []
        add_ons = db.query(AddOn).filter(AddOn.id.in_(
            add_on_ids)).all() if add_on_ids else []
        add_ons_price = sum(a.price for a in add_ons)
        line_total = round((food_item.price + add_ons_price) * ci.quantity, 2)
        subtotal += line_total
        order_items_data.append(
            dict(
                food_item_id=food_item.id,
                food_item_name=food_item.name,
                unit_price=food_item.price,
                quantity=ci.quantity,
                add_ons_price=round(add_ons_price, 2),
                selected_add_on_names=", ".join(
                    a.name for a in add_ons) if add_ons else None,
                line_total=line_total,
            )
        )
        food_item.total_orders += ci.quantity

    # ---- Coupon ----
    usage_count = db.query(Order).filter(
        Order.customer_id == customer.id, Order.coupon_code == cart.coupon_code).count()
    coupon, discount, coupon_error = validate_and_price_coupon(
        db, cart.coupon_code, subtotal, restaurant.id, usage_count, user_id=user.id)
    if cart.coupon_code and coupon_error:
        raise HTTPException(status_code=400, detail=coupon_error)

    # MODULE 42: apply active membership discount / free-delivery automatically
    membership = get_active_membership(db, customer.id)

    breakdown = compute_price_breakdown(
        db, subtotal, restaurant.latitude, restaurant.longitude, address.latitude, address.longitude, coupon, discount, membership
    )

    # ---- Payment (mock gateway) ----
    if method == PaymentMethod.WALLET:
        wallet = db.query(Wallet).filter(Wallet.user_id == user.id).first()
        if not wallet or wallet.balance < breakdown.total_amount:
            raise HTTPException(
                status_code=400, detail="Insufficient wallet balance.")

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
        coupon_code=coupon.code if coupon else None,
        payment_method=method.value,
        special_instructions=payload.special_instructions,
        estimated_delivery_minutes=max(
            10, int(round(breakdown.distance_km * 3)) + 20),
    )
    db.add(order)
    db.flush()

    for data in order_items_data:
        db.add(OrderItem(order_id=order.id, **data))

    # ---- Deduct inventory ingredients (MODULE 24 integration) ----
    for data in order_items_data:
        requirements = db.query(FoodItemIngredient).filter(
            FoodItemIngredient.food_item_id == data["food_item_id"]).all()
        for req in requirements:
            ingredient = db.get(Ingredient, req.ingredient_id)
            if ingredient:
                deduction = req.quantity_required * data["quantity"]
                ingredient.current_stock = max(
                    0.0, ingredient.current_stock - deduction)
                db.add(
                    InventoryMovement(
                        ingredient_id=ingredient.id,
                        movement_type=StockMovementType.DEDUCTION,
                        quantity=deduction,
                        note=f"Order {order.order_number}",
                    )
                )

    # ---- Settle payment ----
    if method == PaymentMethod.COD:
        payment_status = PaymentStatus.PENDING
        order.is_paid = False
    elif method == PaymentMethod.WALLET:
        wallet = db.query(Wallet).filter(Wallet.user_id == user.id).first()
        wallet.balance = round(wallet.balance - breakdown.total_amount, 2)
        db.add(
            WalletTransaction(
                wallet_id=wallet.id,
                type=WalletTransactionType.ORDER_PAYMENT,
                amount=-breakdown.total_amount,
                balance_after=wallet.balance,
                description=f"Payment for order {order.order_number}",
            )
        )
        payment_status = PaymentStatus.SUCCESS
        order.is_paid = True
    else:
        # CARD / UPI / NET_BANKING via mock payment gateway -- always succeeds in this environment.
        payment_status = PaymentStatus.SUCCESS
        order.is_paid = True

    db.add(
        Payment(
            order_id=order.id,
            method=method,
            status=payment_status,
            amount=breakdown.total_amount,
            transaction_ref=generate_transaction_ref(),
            gateway_response="Payment authorized by mock_gateway." if payment_status == PaymentStatus.SUCCESS else "Cash to be collected on delivery.",
        )
    )

    # ---- Delivery record (MODULE 10 / 11) ----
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

    if coupon:
        coupon.times_used += 1
        # MODULE 43: CASHBACK coupons credit the wallet after the order is placed rather than
        # discounting the subtotal directly.
        if coupon.coupon_type.value == "CASHBACK":
            cashback_amount = round(
                breakdown.subtotal * (coupon.value / 100.0), 2)
            wallet = db.query(Wallet).filter(Wallet.user_id == user.id).first()
            if wallet and cashback_amount > 0:
                wallet.balance = round(wallet.balance + cashback_amount, 2)
                db.add(
                    WalletTransaction(
                        wallet_id=wallet.id,
                        type=WalletTransactionType.CASHBACK,
                        amount=cashback_amount,
                        balance_after=wallet.balance,
                        description=f"Cashback coupon {coupon.code} on order {order.order_number}",
                    )
                )

    # ---- Clear cart ----
    db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
    cart.restaurant_id = None
    cart.coupon_code = None

    notify_order_status(db, user.id, order.id,
                        order.order_number, OrderStatus.PLACED.value)
    log_action(db, AuditCategory.ORDER_ACTIVITY, "ORDER_PLACED",
               user_id=user.id, details=order.order_number)
    log_action(db, AuditCategory.PAYMENT,
               f"PAYMENT_{payment_status.value}", user_id=user.id, details=order.order_number)

    db.flush()
    maybe_reward_referral_on_first_order(db, order)

    db.commit()
    db.refresh(order)
    return order


@router.get("/my", response_model=List[OrderSummary])
def my_orders(status_filter: Optional[OrderStatus] = Query(None, alias="status"), user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer_profile(db, user)
    query = db.query(Order).filter(Order.customer_id == customer.id)
    if status_filter:
        query = query.filter(Order.status == status_filter)
    return query.order_by(Order.created_at.desc()).all()


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    _authorize_order_access(db, order, user)
    return order


@router.patch("/{order_id}/cancel", response_model=OrderOut)
def cancel_order(order_id: int, payload: OrderStatusUpdate, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    _authorize_order_access(db, order, user)

    if order.status in (OrderStatus.DELIVERED, OrderStatus.CANCELLED, OrderStatus.OUT_FOR_DELIVERY):
        raise HTTPException(
            status_code=400, detail=f"Order cannot be cancelled once it is {order.status.value}.")

    order.status = OrderStatus.CANCELLED
    order.cancellation_reason = payload.reason or "Cancelled by customer."

    if order.is_paid:
        from app.models.refund import Refund, RefundReason, RefundStatus
        db.add(
            Refund(
                order_id=order.id,
                reason=RefundReason.ORDER_CANCELLED,
                reason_note=order.cancellation_reason,
                status=RefundStatus.REQUESTED,
                amount=order.total_amount,
            )
        )

    notify_order_status(db, order.customer.user_id, order.id,
                        order.order_number, OrderStatus.CANCELLED.value)
    log_action(db, AuditCategory.ORDER_ACTIVITY, "ORDER_CANCELLED",
               user_id=user.id, details=order.order_number)
    db.commit()
    db.refresh(order)
    return order


@router.post("/{order_id}/reorder", status_code=201)
def reorder(order_id: int, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    """MODULE 8: Reorder Previous Orders -- repopulates the customer's cart."""
    customer = _customer_profile(db, user)
    old_order = db.get(Order, order_id)
    if not old_order or old_order.customer_id != customer.id:
        raise HTTPException(status_code=404, detail="Order not found.")

    cart = db.query(Cart).filter(Cart.customer_id == customer.id).first()
    if not cart:
        cart = Cart(customer_id=customer.id)
        db.add(cart)
        db.flush()

    db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
    cart.restaurant_id = old_order.restaurant_id
    cart.coupon_code = None

    skipped = []
    for oi in old_order.items:
        food_item = db.get(FoodItem, oi.food_item_id)
        if not food_item or not food_item.is_available:
            skipped.append(oi.food_item_name)
            continue
        db.add(CartItem(cart_id=cart.id,
               food_item_id=food_item.id, quantity=oi.quantity))

    db.commit()
    return {"message": "Items added to cart.", "skipped_unavailable_items": skipped}


# ---------- ADMIN: platform-wide order oversight (feeds MODULE 23 Live Orders) ----------
@router.get("", response_model=List[OrderSummary])
def list_all_orders(
    status_filter: Optional[OrderStatus] = Query(None, alias="status"),
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required.")
    query = db.query(Order)
    if status_filter:
        query = query.filter(Order.status == status_filter)
    return query.order_by(Order.created_at.desc()).limit(500).all()
