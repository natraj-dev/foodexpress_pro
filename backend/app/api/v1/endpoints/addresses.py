
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, require_customer
from app.db.session import get_db
from app.models.restaurant import Restaurant
from app.models.user import Address, Customer, Favorite, User
from app.schemas.restaurant import RestaurantListItem
from app.schemas.user import AddressCreate, AddressOut, AddressUpdate

router = APIRouter(tags=["Addresses & Favorites"])


@router.get("/addresses", response_model=List[AddressOut])
def list_addresses(user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    return db.query(Address).filter(Address.user_id == user.id).order_by(Address.is_default.desc()).all()


@router.post("/addresses", response_model=AddressOut, status_code=201)
def create_address(payload: AddressCreate, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    if payload.is_default:
        db.query(Address).filter(Address.user_id ==
                                 user.id).update({"is_default": False})
    address = Address(user_id=user.id, **payload.model_dump())
    db.add(address)
    db.commit()
    db.refresh(address)
    return address


@router.put("/addresses/{address_id}", response_model=AddressOut)
def update_address(
    address_id: int, payload: AddressUpdate, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)
):
    address = db.query(Address).filter(
        Address.id == address_id, Address.user_id == user.id).first()
    if not address:
        raise HTTPException(status_code=404, detail="Address not found.")
    data = payload.model_dump(exclude_unset=True)
    if data.get("is_default"):
        db.query(Address).filter(Address.user_id ==
                                 user.id).update({"is_default": False})
    for field, value in data.items():
        setattr(address, field, value)
    db.commit()
    db.refresh(address)
    return address


@router.delete("/addresses/{address_id}", status_code=204)
def delete_address(address_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    address = db.query(Address).filter(
        Address.id == address_id, Address.user_id == user.id).first()
    if not address:
        raise HTTPException(status_code=404, detail="Address not found.")
    db.delete(address)
    db.commit()
    return None


@router.get("/favorites", response_model=List[RestaurantListItem])
def list_favorites(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    profile = db.query(Customer).filter(Customer.user_id == user.id).first()
    favorites = db.query(Favorite).filter(
        Favorite.customer_id == profile.id).all()
    return [f.restaurant for f in favorites]


@router.post("/favorites/{restaurant_id}", status_code=201)
def add_favorite(restaurant_id: int, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    profile = db.query(Customer).filter(Customer.user_id == user.id).first()
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    existing = db.query(Favorite).filter(Favorite.customer_id ==
                                         profile.id, Favorite.restaurant_id == restaurant_id).first()
    if existing:
        return {"message": "Already in favorites."}
    db.add(Favorite(customer_id=profile.id, restaurant_id=restaurant_id))
    db.commit()
    return {"message": "Added to favorites."}


@router.delete("/favorites/{restaurant_id}", status_code=204)
def remove_favorite(restaurant_id: int, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    profile = db.query(Customer).filter(Customer.user_id == user.id).first()
    fav = db.query(Favorite).filter(Favorite.customer_id ==
                                    profile.id, Favorite.restaurant_id == restaurant_id).first()
    if fav:
        db.delete(fav)
        db.commit()
    return None
