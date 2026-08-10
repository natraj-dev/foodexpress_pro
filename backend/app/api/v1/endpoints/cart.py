
from __future__ import annotations

import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import require_customer
from app.db.session import get_db
from app.models.menu import AddOn, FoodItem
from app.models.order import Cart, CartItem, Order
from app.models.restaurant import Restaurant
from app.models.user import Address, Customer, User
from app.schemas.order import ApplyCouponRequest, CartItemAdd, CartItemOut, CartItemUpdate, CartOut
from app.services.pricing_service import compute_price_breakdown, validate_and_price_coupon
from app.services.membership_service import get_active_membership

router = APIRouter(prefix="/cart", tags=["Cart"])


def _get_or_create_cart(db: Session, customer: Customer) -> Cart:
    cart = db.query(Cart).filter(Cart.customer_id == customer.id).first()
    if not cart:
        cart = Cart(customer_id=customer.id)
        db.add(cart)
        db.flush()
    return cart


def _customer_profile(db: Session, user: User) -> Customer:
    profile = db.query(Customer).filter(Customer.user_id == user.id).first()
    if not profile:
        raise HTTPException(
            status_code=404, detail="Customer profile not found.")
    return profile


def _line_total(food_item: FoodItem, quantity: int, add_on_ids: Optional[List[int]], db: Session) -> tuple[float, float, list[str]]:
    add_ons_price = 0.0
    names: list[str] = []
    if add_on_ids:
        add_ons = db.query(AddOn).filter(AddOn.id.in_(
            add_on_ids), AddOn.food_item_id == food_item.id).all()
        add_ons_price = sum(a.price for a in add_ons)
        names = [a.name for a in add_ons]
    line_total = (food_item.price + add_ons_price) * quantity
    return round(add_ons_price, 2), round(line_total, 2), names


def _build_cart_out(db: Session, cart: Cart, customer: Customer) -> CartOut:
    items_out: List[CartItemOut] = []
    subtotal = 0.0
    restaurant_name = None

    for ci in cart.items:
        food_item = db.get(FoodItem, ci.food_item_id)
        if not food_item:
            continue
        add_on_ids = json.loads(
            ci.selected_add_on_ids) if ci.selected_add_on_ids else []
        add_ons_price, line_total, names = _line_total(
            food_item, ci.quantity, add_on_ids, db)
        subtotal += line_total
        items_out.append(
            CartItemOut(
                id=ci.id,
                food_item_id=food_item.id,
                food_item_name=food_item.name,
                unit_price=food_item.price,
                quantity=ci.quantity,
                add_ons_total=add_ons_price,
                selected_add_on_names=names,
                special_instructions=ci.special_instructions,
                line_total=line_total,
            )
        )

    discount = 0.0
    coupon_error = None
    coupon = None
    if cart.restaurant_id:
        restaurant = db.get(Restaurant, cart.restaurant_id)
        restaurant_name = restaurant.name if restaurant else None
        if cart.coupon_code and restaurant:
            usage_count = (
                db.query(Order)
                .filter(Order.customer_id == customer.id, Order.coupon_code == cart.coupon_code)
                .count()
            )
            coupon, discount, coupon_error = validate_and_price_coupon(
                db, cart.coupon_code, subtotal, restaurant.id, usage_count, user_id=customer.user_id
            )

        default_address = db.query(Address).filter(Address.user_id == customer.user_id, Address.is_default == True).first()  # noqa: E712
        if restaurant and default_address:
            membership = get_active_membership(db, customer.id)
            breakdown = compute_price_breakdown(
                db, subtotal, restaurant.latitude, restaurant.longitude,
                default_address.latitude, default_address.longitude, coupon, discount, membership,
            )
            est_tax, est_fee, est_total = breakdown.tax_amount, breakdown.delivery_fee, breakdown.total_amount
        else:
            est_tax = est_fee = est_total = 0.0
    else:
        est_tax = est_fee = est_total = 0.0

    return CartOut(
        restaurant_id=cart.restaurant_id,
        restaurant_name=restaurant_name,
        items=items_out,
        coupon_code=cart.coupon_code if not coupon_error else None,
        subtotal=round(subtotal, 2),
        discount_amount=discount,
        estimated_tax=est_tax,
        estimated_delivery_fee=est_fee,
        estimated_total=est_total if cart.restaurant_id else round(
            subtotal, 2),
    )


@router.get("", response_model=CartOut)
def get_cart(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer_profile(db, user)
    cart = _get_or_create_cart(db, customer)
    db.commit()
    return _build_cart_out(db, cart, customer)


@router.post("/items", response_model=CartOut, status_code=201)
def add_item(
    payload: CartItemAdd,
    replace_existing: bool = Query(
        False, description="If true, clears the cart when switching restaurants"),
    user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    customer = _customer_profile(db, user)
    cart = _get_or_create_cart(db, customer)

    food_item = db.get(FoodItem, payload.food_item_id)
    if not food_item or not food_item.is_available:
        raise HTTPException(
            status_code=404, detail="Food item not found or currently unavailable.")

    if cart.restaurant_id and cart.restaurant_id != food_item.restaurant_id:
        if not replace_existing:
            raise HTTPException(
                status_code=409,
                detail="Your cart contains items from a different restaurant. Pass replace_existing=true to clear it and continue.",
            )
        db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
        cart.coupon_code = None

    cart.restaurant_id = food_item.restaurant_id

    existing = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.food_item_id == payload.food_item_id,
        CartItem.selected_add_on_ids == (json.dumps(
            sorted(payload.selected_add_on_ids)) if payload.selected_add_on_ids else None),
    ).first()

    if existing:
        existing.quantity += payload.quantity
    else:
        db.add(
            CartItem(
                cart_id=cart.id,
                food_item_id=payload.food_item_id,
                quantity=payload.quantity,
                selected_add_on_ids=json.dumps(
                    sorted(payload.selected_add_on_ids)) if payload.selected_add_on_ids else None,
                special_instructions=payload.special_instructions,
            )
        )
    db.commit()
    db.refresh(cart)
    return _build_cart_out(db, cart, customer)


@router.put("/items/{item_id}", response_model=CartOut)
def update_item(item_id: int, payload: CartItemUpdate, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer_profile(db, user)
    cart = _get_or_create_cart(db, customer)
    item = db.query(CartItem).filter(CartItem.id == item_id,
                                     CartItem.cart_id == cart.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found.")
    item.quantity = payload.quantity
    db.commit()
    return _build_cart_out(db, cart, customer)


@router.delete("/items/{item_id}", response_model=CartOut)
def remove_item(item_id: int, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer_profile(db, user)
    cart = _get_or_create_cart(db, customer)
    item = db.query(CartItem).filter(CartItem.id == item_id,
                                     CartItem.cart_id == cart.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found.")
    db.delete(item)
    db.flush()
    if not db.query(CartItem).filter(CartItem.cart_id == cart.id).count():
        cart.restaurant_id = None
        cart.coupon_code = None
    db.commit()
    return _build_cart_out(db, cart, customer)


@router.delete("", response_model=CartOut)
def clear_cart(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer_profile(db, user)
    cart = _get_or_create_cart(db, customer)
    db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
    cart.restaurant_id = None
    cart.coupon_code = None
    db.commit()
    return _build_cart_out(db, cart, customer)


@router.post("/coupon", response_model=CartOut)
def apply_coupon(payload: ApplyCouponRequest, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer_profile(db, user)
    cart = _get_or_create_cart(db, customer)
    if not cart.restaurant_id:
        raise HTTPException(
            status_code=400, detail="Add items to your cart before applying a coupon.")

    subtotal = sum(ci.food_item.price * ci.quantity for ci in cart.items)
    usage_count = db.query(Order).filter(
        Order.customer_id == customer.id, Order.coupon_code == payload.coupon_code).count()
    coupon, discount, error = validate_and_price_coupon(
        db, payload.coupon_code, subtotal, cart.restaurant_id, usage_count, user_id=user.id)
    if error:
        raise HTTPException(status_code=400, detail=error)

    cart.coupon_code = coupon.code
    db.commit()
    return _build_cart_out(db, cart, customer)


@router.delete("/coupon", response_model=CartOut)
def remove_coupon(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer_profile(db, user)
    cart = _get_or_create_cart(db, customer)
    cart.coupon_code = None
    db.commit()
    return _build_cart_out(db, cart, customer)
