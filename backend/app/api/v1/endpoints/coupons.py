
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import require_admin, require_restaurant_owner
from app.models.audit import AuditCategory
from app.models.coupon import Coupon, CouponScope
from app.models.restaurant import Restaurant
from app.models.user import RestaurantOwner, User, UserRole
from app.db.session import get_db
from app.schemas.coupon import CouponCreate, CouponOut, CouponUpdate
from app.services.audit_service import log_action

router = APIRouter(prefix="/coupons", tags=["Coupons & Promotions"])


def _authorize_restaurant(db: Session, restaurant_id: int, user: User) -> Restaurant:
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    if user.role != UserRole.ADMIN:
        owner = db.query(RestaurantOwner).filter(
            RestaurantOwner.user_id == user.id).first()
        if not owner or restaurant.owner_id != owner.id:
            raise HTTPException(
                status_code=403, detail="You do not manage this restaurant.")
    return restaurant


@router.get("/active", response_model=List[CouponOut])
def list_active_coupons(restaurant_id: Optional[int] = None, db: Session = Depends(get_db)):
    """Public: coupons a customer can currently see/apply (platform-wide + this restaurant's own)."""
    query = db.query(Coupon).filter(Coupon.is_active == True)  # noqa: E712
    if restaurant_id:
        query = query.filter(
            (Coupon.scope == CouponScope.PLATFORM_WIDE)
            | ((Coupon.scope == CouponScope.RESTAURANT_SPECIFIC) & (Coupon.restaurant_id == restaurant_id))
        )
    else:
        query = query.filter(Coupon.scope == CouponScope.PLATFORM_WIDE)
    return query.all()


@router.post("", response_model=CouponOut, status_code=201)
def create_coupon(payload: CouponCreate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    if payload.scope == CouponScope.RESTAURANT_SPECIFIC:
        if not payload.restaurant_id:
            raise HTTPException(
                status_code=400, detail="restaurant_id is required for a restaurant-specific coupon.")
        _authorize_restaurant(db, payload.restaurant_id, user)
    elif user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=403, detail="Only admins can create platform-wide coupons.")

    existing = db.query(Coupon).filter(
        Coupon.code == payload.code.upper()).first()
    if existing:
        raise HTTPException(
            status_code=400, detail="A coupon with this code already exists.")

    data = payload.model_dump()
    data["code"] = data["code"].upper()
    coupon = Coupon(**data)
    db.add(coupon)
    log_action(db, AuditCategory.ADMIN_ACTION, "COUPON_CREATED",
               user_id=user.id, details=coupon.code)
    db.commit()
    db.refresh(coupon)
    return coupon


@router.get("", response_model=List[CouponOut])
def list_coupons(
    restaurant_id: Optional[int] = Query(None),
    user: User = Depends(require_restaurant_owner),
    db: Session = Depends(get_db),
):
    query = db.query(Coupon)
    if user.role == UserRole.ADMIN:
        if restaurant_id:
            query = query.filter(Coupon.restaurant_id == restaurant_id)
    else:
        owner = db.query(RestaurantOwner).filter(
            RestaurantOwner.user_id == user.id).first()
        restaurant_ids = [r.id for r in db.query(Restaurant).filter(
            Restaurant.owner_id == owner.id).all()] if owner else []
        query = query.filter(Coupon.restaurant_id.in_(restaurant_ids))
    return query.order_by(Coupon.created_at.desc()).all()


@router.put("/{coupon_id}", response_model=CouponOut)
def update_coupon(coupon_id: int, payload: CouponUpdate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    coupon = db.get(Coupon, coupon_id)
    if not coupon:
        raise HTTPException(status_code=404, detail="Coupon not found.")
    if coupon.scope == CouponScope.RESTAURANT_SPECIFIC:
        _authorize_restaurant(db, coupon.restaurant_id, user)
    elif user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=403, detail="Only admins can edit platform-wide coupons.")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(coupon, field, value)
    db.commit()
    db.refresh(coupon)
    return coupon


@router.delete("/{coupon_id}", status_code=204)
def deactivate_coupon(coupon_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    coupon = db.get(Coupon, coupon_id)
    if not coupon:
        raise HTTPException(status_code=404, detail="Coupon not found.")
    if coupon.scope == CouponScope.RESTAURANT_SPECIFIC:
        _authorize_restaurant(db, coupon.restaurant_id, user)
    elif user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=403, detail="Only admins can remove platform-wide coupons.")
    coupon.is_active = False
    db.commit()
    return None
