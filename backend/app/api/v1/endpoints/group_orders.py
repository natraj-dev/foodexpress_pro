
from __future__ import annotations

import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import require_customer
from app.db.session import get_db
from app.models.audit import AuditCategory
from app.models.delivery import Delivery, DeliveryStatus
from app.models.menu import AddOn, FoodItem
from app.models.order import Order, OrderItem, OrderStatus
from app.models.group_order import GroupOrder, GroupOrderItem, GroupOrderMember, GroupOrderStatus
from app.models.restaurant import Restaurant, RestaurantStatus
from app.models.user import Address, Customer, User
from app.schemas.group_order import (
    GroupOrderCreate,
    GroupOrderItemAdd,
    GroupOrderItemOut,
    GroupOrderMemberOut,
    GroupOrderOut,
)
from app.services.audit_service import log_action
from app.services.membership_service import get_active_membership
from app.services.notification_service import notify
from app.models.notification import NotificationType
from app.services.pricing_service import compute_price_breakdown
from app.utils.order_number import generate_order_number

router = APIRouter(prefix="/group-orders", tags=["Group Ordering"])


def _customer(db: Session, user: User) -> Customer:
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    if not customer:
        raise HTTPException(
            status_code=404, detail="Customer profile not found.")
    return customer


def _serialize(db: Session, group: GroupOrder) -> GroupOrderOut:
    restaurant = db.get(Restaurant, group.restaurant_id)
    members_out = []
    grand_total = 0.0
    for member in group.members:
        items_out = []
        member_subtotal = 0.0
        for item in member.items:
            food_item = db.get(FoodItem, item.food_item_id)
            if not food_item:
                continue
            add_on_ids = json.loads(
                item.selected_add_on_ids) if item.selected_add_on_ids else []
            add_ons_price = sum(a.price for a in db.query(AddOn).filter(
                AddOn.id.in_(add_on_ids)).all()) if add_on_ids else 0.0
            line_total = round(
                (food_item.price + add_ons_price) * item.quantity, 2)
            member_subtotal += line_total
            items_out.append(
                GroupOrderItemOut(id=item.id, food_item_id=food_item.id, food_item_name=food_item.name,
                                  quantity=item.quantity, unit_price=food_item.price, line_total=line_total)
            )
        grand_total += member_subtotal
        members_out.append(
            GroupOrderMemberOut(id=member.id, customer_id=member.customer_id, display_name=member.display_name,
                                is_host=member.is_host, has_finalized=member.has_finalized, items=items_out, subtotal=round(member_subtotal, 2))
        )

    return GroupOrderOut(
        id=group.id, restaurant_id=group.restaurant_id, restaurant_name=restaurant.name if restaurant else "",
        join_code=group.join_code, status=group.status, delivery_address_id=group.delivery_address_id,
        order_id=group.order_id, members=members_out, grand_total=round(grand_total, 2), created_at=group.created_at,
    )


def _get_membership_or_404(db: Session, group_id: int, customer_id: int) -> GroupOrderMember:
    member = db.query(GroupOrderMember).filter(GroupOrderMember.group_order_id ==
                                               group_id, GroupOrderMember.customer_id == customer_id).first()
    if not member:
        raise HTTPException(
            status_code=403, detail="You are not part of this group order.")
    return member


@router.post("", response_model=GroupOrderOut, status_code=201)
def create_group_order(payload: GroupOrderCreate, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer(db, user)
    restaurant = db.get(Restaurant, payload.restaurant_id)
    if not restaurant or restaurant.status != RestaurantStatus.APPROVED:
        raise HTTPException(
            status_code=404, detail="Restaurant not available.")

    group = GroupOrder(host_customer_id=customer.id, restaurant_id=payload.restaurant_id,
                       delivery_address_id=payload.delivery_address_id)
    db.add(group)
    db.flush()
    db.add(GroupOrderMember(group_order_id=group.id,
           customer_id=customer.id, display_name=user.full_name, is_host=True))
    db.commit()
    db.refresh(group)
    return _serialize(db, group)


@router.get("/my", response_model=List[GroupOrderOut])
def my_group_orders(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer(db, user)
    member_group_ids = [m.group_order_id for m in db.query(
        GroupOrderMember).filter(GroupOrderMember.customer_id == customer.id).all()]
    groups = db.query(GroupOrder).filter(GroupOrder.id.in_(
        member_group_ids)).order_by(GroupOrder.created_at.desc()).all()
    return [_serialize(db, g) for g in groups]


@router.get("/{group_id}", response_model=GroupOrderOut)
def get_group_order(group_id: int, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer(db, user)
    group = db.get(GroupOrder, group_id)
    if not group:
        raise HTTPException(status_code=404, detail="Group order not found.")
    _get_membership_or_404(db, group_id, customer.id)
    return _serialize(db, group)


@router.post("/join/{join_code}", response_model=GroupOrderOut)
def join_group_order(join_code: str, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer(db, user)
    group = db.query(GroupOrder).filter(
        GroupOrder.join_code == join_code.upper()).first()
    if not group:
        raise HTTPException(status_code=404, detail="Invalid join code.")
    if group.status != GroupOrderStatus.OPEN:
        raise HTTPException(
            status_code=400, detail="This group order is no longer accepting participants.")

    existing = db.query(GroupOrderMember).filter(GroupOrderMember.group_order_id ==
                                                 group.id, GroupOrderMember.customer_id == customer.id).first()
    if not existing:
        db.add(GroupOrderMember(group_order_id=group.id,
               customer_id=customer.id, display_name=user.full_name))
        db.commit()
    return _serialize(db, group)


@router.post("/{group_id}/items", response_model=GroupOrderOut)
def add_group_item(group_id: int, payload: GroupOrderItemAdd, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer(db, user)
    group = db.get(GroupOrder, group_id)
    if not group:
        raise HTTPException(status_code=404, detail="Group order not found.")
    if group.status != GroupOrderStatus.OPEN:
        raise HTTPException(
            status_code=400, detail="This group order is locked.")
    member = _get_membership_or_404(db, group_id, customer.id)

    food_item = db.get(FoodItem, payload.food_item_id)
    if not food_item or food_item.restaurant_id != group.restaurant_id:
        raise HTTPException(
            status_code=400, detail="This item does not belong to the group's restaurant.")

    db.add(
        GroupOrderItem(
            member_id=member.id, food_item_id=payload.food_item_id, quantity=payload.quantity,
            selected_add_on_ids=json.dumps(
                payload.selected_add_on_ids) if payload.selected_add_on_ids else None,
        )
    )
    db.commit()
    return _serialize(db, group)


@router.delete("/{group_id}/items/{item_id}", response_model=GroupOrderOut)
def remove_group_item(group_id: int, item_id: int, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer(db, user)
    member = _get_membership_or_404(db, group_id, customer.id)
    item = db.query(GroupOrderItem).filter(GroupOrderItem.id ==
                                           item_id, GroupOrderItem.member_id == member.id).first()
    if not item:
        raise HTTPException(
            status_code=404, detail="Item not found in your selection.")
    db.delete(item)
    db.commit()
    return _serialize(db, db.get(GroupOrder, group_id))


@router.patch("/{group_id}/finalize", response_model=GroupOrderOut)
def finalize_my_selection(group_id: int, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer(db, user)
    member = _get_membership_or_404(db, group_id, customer.id)
    member.has_finalized = True
    db.commit()
    return _serialize(db, db.get(GroupOrder, group_id))


@router.patch("/{group_id}/lock", response_model=GroupOrderOut)
def lock_group_order(group_id: int, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = _customer(db, user)
    group = db.get(GroupOrder, group_id)
    if not group or group.host_customer_id != customer.id:
        raise HTTPException(
            status_code=403, detail="Only the host can lock this group order.")
    group.status = GroupOrderStatus.LOCKED
    for member in group.members:
        if not member.is_host:
            notify(db, member.customer.user_id, NotificationType.SYSTEM, "Group order locked",
                   "The host has locked the group order -- it will be placed shortly.")
    db.commit()
    return _serialize(db, group)


@router.post("/{group_id}/place", response_model=GroupOrderOut)
def place_group_order(
    group_id: int,
    payment_method: str = Query("CARD"),
    delivery_address_id: Optional[int] = Query(None),
    user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    """MODULE 32: Group Payment -- the host completes payment for the combined order."""
    customer = _customer(db, user)
    group = db.get(GroupOrder, group_id)
    if not group or group.host_customer_id != customer.id:
        raise HTTPException(
            status_code=403, detail="Only the host can place this group order.")
    if group.status == GroupOrderStatus.PLACED:
        raise HTTPException(
            status_code=400, detail="This group order has already been placed.")
    if delivery_address_id:
        address_check = db.query(Address).filter(
            Address.id == delivery_address_id, Address.user_id == user.id).first()
        if not address_check:
            raise HTTPException(
                status_code=400, detail="Invalid delivery address.")
        group.delivery_address_id = delivery_address_id
    if not group.delivery_address_id:
        raise HTTPException(
            status_code=400, detail="Set a delivery address before placing the order.")

    address = db.get(Address, group.delivery_address_id)
    restaurant = db.get(Restaurant, group.restaurant_id)

    subtotal = 0.0
    order_items_data = []
    for member in group.members:
        for item in member.items:
            food_item = db.get(FoodItem, item.food_item_id)
            if not food_item or not food_item.is_available:
                continue
            add_on_ids = json.loads(
                item.selected_add_on_ids) if item.selected_add_on_ids else []
            add_ons = db.query(AddOn).filter(AddOn.id.in_(
                add_on_ids)).all() if add_on_ids else []
            add_ons_price = sum(a.price for a in add_ons)
            line_total = round(
                (food_item.price + add_ons_price) * item.quantity, 2)
            subtotal += line_total
            order_items_data.append(
                dict(
                    food_item_id=food_item.id, food_item_name=f"{food_item.name} (for {member.display_name})",
                    unit_price=food_item.price, quantity=item.quantity, add_ons_price=round(
                        add_ons_price, 2),
                    selected_add_on_names=", ".join(a.name for a in add_ons) if add_ons else None, line_total=line_total,
                )
            )
            food_item.total_orders += item.quantity

    if not order_items_data:
        raise HTTPException(
            status_code=400, detail="No items have been added to this group order yet.")

    membership = get_active_membership(db, customer.id)
    breakdown = compute_price_breakdown(
        db, subtotal, restaurant.latitude, restaurant.longitude, address.latitude, address.longitude, None, 0.0, membership)

    order = Order(
        order_number=generate_order_number(), customer_id=customer.id, restaurant_id=restaurant.id, delivery_address_id=address.id,
        status=OrderStatus.PLACED, subtotal=breakdown.subtotal, tax_amount=breakdown.tax_amount, delivery_fee=breakdown.delivery_fee,
        discount_amount=breakdown.discount_amount, total_amount=breakdown.total_amount, payment_method=payment_method,
        is_paid=True, special_instructions="Group order", estimated_delivery_minutes=max(10, int(round(breakdown.distance_km * 3)) + 20),
    )
    db.add(order)
    db.flush()
    for data in order_items_data:
        db.add(OrderItem(order_id=order.id, **data))
    db.add(Delivery(order_id=order.id, status=DeliveryStatus.UNASSIGNED, pickup_lat=restaurant.latitude, pickup_lng=restaurant.longitude,
           drop_lat=address.latitude, drop_lng=address.longitude, distance_km=breakdown.distance_km, estimated_minutes=order.estimated_delivery_minutes))

    group.status = GroupOrderStatus.PLACED
    group.order_id = order.id
    for member in group.members:
        notify(db, member.customer.user_id, NotificationType.ORDER_CONFIRMED, "Group order placed!",
               f"Your group order at {restaurant.name} has been placed. Order #{order.order_number}.", related_order_id=order.id)

    log_action(db, AuditCategory.ORDER_ACTIVITY, "GROUP_ORDER_PLACED",
               user_id=user.id, details=order.order_number)
    db.commit()
    db.refresh(group)
    return _serialize(db, group)
