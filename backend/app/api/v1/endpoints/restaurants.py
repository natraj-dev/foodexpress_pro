
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, require_admin, require_restaurant_owner
from app.db.session import get_db
from app.models.audit import AuditCategory
from app.models.restaurant import Restaurant, RestaurantStatus
from app.models.user import RestaurantOwner, User, UserRole
from app.schemas.restaurant import (
    RestaurantApproval,
    RestaurantListItem,
    RestaurantOut,
    RestaurantRegister,
    RestaurantUpdate,
)
from app.services.audit_service import log_action

router = APIRouter(prefix="/restaurants", tags=["Restaurants"])


def _owner_or_404(db: Session, user: User) -> RestaurantOwner:
    owner = db.query(RestaurantOwner).filter(
        RestaurantOwner.user_id == user.id).first()
    if not owner:
        raise HTTPException(
            status_code=404, detail="Restaurant owner profile not found.")
    return owner


def _get_owned_restaurant(db: Session, restaurant_id: int, user: User) -> Restaurant:
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    if user.role != UserRole.ADMIN:
        owner = _owner_or_404(db, user)
        if restaurant.owner_id != owner.id:
            raise HTTPException(
                status_code=403, detail="You do not manage this restaurant.")
    return restaurant


# ---------- MODULE 3: Registration ----------
@router.post("/register", response_model=RestaurantOut, status_code=201)
def register_restaurant(
    payload: RestaurantRegister, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    owner = db.query(RestaurantOwner).filter(
        RestaurantOwner.user_id == user.id).first()
    if not owner:
        owner = RestaurantOwner(user_id=user.id)
        db.add(owner)
        db.flush()

    restaurant = Restaurant(
        owner_id=owner.id, status=RestaurantStatus.PENDING_VERIFICATION, **payload.model_dump())
    db.add(restaurant)
    log_action(db, AuditCategory.ADMIN_ACTION, "RESTAURANT_REGISTERED",
               user_id=user.id, details=payload.name)
    db.commit()
    db.refresh(restaurant)
    return restaurant


@router.get("/my", response_model=List[RestaurantOut])
def my_restaurants(user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    owner = _owner_or_404(db, user)
    return db.query(Restaurant).filter(Restaurant.owner_id == owner.id).all()


# ---------- MODULE 4: Discovery (public) ----------
@router.get("", response_model=List[RestaurantListItem])
def list_restaurants(
    city: Optional[str] = None,
    cuisine: Optional[str] = None,
    search: Optional[str] = None,
    is_open: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Restaurant).filter(
        Restaurant.status == RestaurantStatus.APPROVED)
    if city:
        query = query.filter(Restaurant.city.ilike(f"%{city}%"))
    if cuisine:
        query = query.filter(Restaurant.cuisine_types.ilike(f"%{cuisine}%"))
    if is_open is not None:
        query = query.filter(Restaurant.is_open_now == is_open)
    if search:
        query = query.filter(
            or_(Restaurant.name.ilike(
                f"%{search}%"), Restaurant.cuisine_types.ilike(f"%{search}%"))
        )
    return query.order_by(Restaurant.is_featured.desc(), Restaurant.avg_rating.desc()).all()


@router.get("/{restaurant_id}", response_model=RestaurantOut)
def get_restaurant(restaurant_id: int, db: Session = Depends(get_db)):
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    return restaurant


# ---------- MODULE 4: Management ----------
@router.put("/{restaurant_id}", response_model=RestaurantOut)
def update_restaurant(
    restaurant_id: int, payload: RestaurantUpdate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    restaurant = _get_owned_restaurant(db, restaurant_id, user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(restaurant, field, value)
    db.commit()
    db.refresh(restaurant)
    return restaurant


@router.patch("/{restaurant_id}/toggle-open", response_model=RestaurantOut)
def toggle_open_status(restaurant_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    restaurant = _get_owned_restaurant(db, restaurant_id, user)
    restaurant.is_open_now = not restaurant.is_open_now
    db.commit()
    db.refresh(restaurant)
    return restaurant


# ---------- MODULE 3: Admin Verification Queue ----------
@router.get("/admin/pending", response_model=List[RestaurantOut])
def list_pending_restaurants(user: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(Restaurant).filter(Restaurant.status == RestaurantStatus.PENDING_VERIFICATION).all()


@router.patch("/{restaurant_id}/approval", response_model=RestaurantOut)
def approve_or_reject_restaurant(
    restaurant_id: int, payload: RestaurantApproval, user: User = Depends(require_admin), db: Session = Depends(get_db)
):
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    restaurant.status = payload.status
    restaurant.rejection_reason = payload.rejection_reason if payload.status == RestaurantStatus.REJECTED else None
    log_action(
        db, AuditCategory.ADMIN_ACTION, f"RESTAURANT_{payload.status.value}", user_id=user.id, details=restaurant.name
    )
    db.commit()
    db.refresh(restaurant)
    return restaurant
