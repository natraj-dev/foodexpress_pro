
from __future__ import annotations

import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.api.deps import require_restaurant_owner
from app.db.session import get_db
from app.models.menu import AddOn, FoodItem, FoodItemIngredient, MenuCategory
from app.models.restaurant import Restaurant
from app.models.user import RestaurantOwner, User, UserRole
from app.schemas.menu import (
    AddOnCreate,
    CategoryCreate,
    CategoryOut,
    CategoryUpdate,
    FoodItemCreate,
    FoodItemOut,
    FoodItemUpdate,
)

router = APIRouter(tags=["Menu Management"])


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


def _serialize_food_item(item: FoodItem) -> FoodItemOut:
    out = FoodItemOut.model_validate(item)
    return out


# ---------- MODULE 6: Categories ----------
@router.get("/restaurants/{restaurant_id}/categories", response_model=List[CategoryOut])
def list_categories(restaurant_id: int, db: Session = Depends(get_db)):
    return (
        db.query(MenuCategory)
        .filter(MenuCategory.restaurant_id == restaurant_id)
        .order_by(MenuCategory.display_order)
        .all()
    )


@router.post("/restaurants/{restaurant_id}/categories", response_model=CategoryOut, status_code=201)
def create_category(
    restaurant_id: int, payload: CategoryCreate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    _authorize_restaurant(db, restaurant_id, user)
    category = MenuCategory(restaurant_id=restaurant_id,
                            **payload.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.put("/categories/{category_id}", response_model=CategoryOut)
def update_category(
    category_id: int, payload: CategoryUpdate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    category = db.get(MenuCategory, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found.")
    _authorize_restaurant(db, category.restaurant_id, user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(category, field, value)
    db.commit()
    db.refresh(category)
    return category


@router.delete("/categories/{category_id}", status_code=204)
def delete_category(category_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    category = db.get(MenuCategory, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found.")
    _authorize_restaurant(db, category.restaurant_id, user)
    db.delete(category)
    db.commit()
    return None


# ---------- MODULE 5: Food Items ----------
@router.get("/restaurants/{restaurant_id}/food-items", response_model=List[FoodItemOut])
def list_food_items(
    restaurant_id: int,
    category_id: Optional[int] = None,
    food_type: Optional[str] = None,
    available_only: bool = False,
    db: Session = Depends(get_db),
):
    query = db.query(FoodItem).options(joinedload(FoodItem.add_ons)).filter(
        FoodItem.restaurant_id == restaurant_id)
    if category_id:
        query = query.filter(FoodItem.category_id == category_id)
    if food_type:
        query = query.filter(FoodItem.food_type == food_type)
    if available_only:
        query = query.filter(FoodItem.is_available == True)  # noqa: E712
    return query.all()


@router.get("/food-items/{food_item_id}", response_model=FoodItemOut)
def get_food_item(food_item_id: int, db: Session = Depends(get_db)):
    item = db.query(FoodItem).options(joinedload(FoodItem.add_ons)).filter(
        FoodItem.id == food_item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Food item not found.")
    return item


@router.post("/restaurants/{restaurant_id}/food-items", response_model=FoodItemOut, status_code=201)
def create_food_item(
    restaurant_id: int, payload: FoodItemCreate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    _authorize_restaurant(db, restaurant_id, user)
    category = db.get(MenuCategory, payload.category_id)
    if not category or category.restaurant_id != restaurant_id:
        raise HTTPException(
            status_code=400, detail="Category does not belong to this restaurant.")

    data = payload.model_dump(
        exclude={"add_ons", "ingredients", "combo_item_ids"})
    item = FoodItem(
        restaurant_id=restaurant_id,
        combo_item_ids=json.dumps(
            payload.combo_item_ids) if payload.combo_item_ids else None,
        **data,
    )
    db.add(item)
    db.flush()

    for add_on in payload.add_ons or []:
        db.add(AddOn(food_item_id=item.id, **add_on.model_dump()))

    for ing in payload.ingredients or []:
        db.add(FoodItemIngredient(food_item_id=item.id,
               ingredient_id=ing.ingredient_id, quantity_required=ing.quantity_required))

    db.commit()
    db.refresh(item)
    return item


@router.put("/food-items/{food_item_id}", response_model=FoodItemOut)
def update_food_item(
    food_item_id: int, payload: FoodItemUpdate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    item = db.get(FoodItem, food_item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Food item not found.")
    _authorize_restaurant(db, item.restaurant_id, user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/food-items/{food_item_id}/availability", response_model=FoodItemOut)
def toggle_availability(food_item_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    item = db.get(FoodItem, food_item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Food item not found.")
    _authorize_restaurant(db, item.restaurant_id, user)
    item.is_available = not item.is_available
    db.commit()
    db.refresh(item)
    return item


@router.delete("/food-items/{food_item_id}", status_code=204)
def delete_food_item(food_item_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    item = db.get(FoodItem, food_item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Food item not found.")
    _authorize_restaurant(db, item.restaurant_id, user)
    db.delete(item)
    db.commit()
    return None


@router.post("/food-items/{food_item_id}/add-ons", response_model=FoodItemOut, status_code=201)
def add_add_on(
    food_item_id: int, payload: AddOnCreate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    item = db.get(FoodItem, food_item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Food item not found.")
    _authorize_restaurant(db, item.restaurant_id, user)
    db.add(AddOn(food_item_id=food_item_id, **payload.model_dump()))
    db.commit()
    db.refresh(item)
    return item


@router.delete("/add-ons/{add_on_id}", status_code=204)
def delete_add_on(add_on_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    add_on = db.get(AddOn, add_on_id)
    if not add_on:
        raise HTTPException(status_code=404, detail="Add-on not found.")
    item = db.get(FoodItem, add_on.food_item_id)
    _authorize_restaurant(db, item.restaurant_id, user)
    db.delete(add_on)
    db.commit()
    return None
