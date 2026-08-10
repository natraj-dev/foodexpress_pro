
from __future__ import annotations

from datetime import date, timedelta
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import require_restaurant_owner
from app.models.inventory import Ingredient, IngredientBatch, InventoryMovement, StockMovementType
from app.models.restaurant import Restaurant
from app.models.user import RestaurantOwner, User, UserRole
from app.db.session import get_db
from app.schemas.inventory import (
    IngredientBatchCreate,
    IngredientBatchOut,
    IngredientCreate,
    IngredientOut,
    IngredientUpdate,
    StockMovementCreate,
    StockMovementOut,
)

router = APIRouter(tags=["Inventory Management"])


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


@router.get("/restaurants/{restaurant_id}/ingredients", response_model=List[IngredientOut])
def list_ingredients(
    restaurant_id: int, low_stock_only: bool = False, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    _authorize_restaurant(db, restaurant_id, user)
    ingredients = db.query(Ingredient).filter(
        Ingredient.restaurant_id == restaurant_id).all()
    if low_stock_only:
        ingredients = [i for i in ingredients if i.is_low_stock]
    return ingredients


@router.post("/restaurants/{restaurant_id}/ingredients", response_model=IngredientOut, status_code=201)
def create_ingredient(
    restaurant_id: int, payload: IngredientCreate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    _authorize_restaurant(db, restaurant_id, user)
    ingredient = Ingredient(restaurant_id=restaurant_id,
                            **payload.model_dump())
    db.add(ingredient)
    db.flush()
    if ingredient.current_stock > 0:
        db.add(
            InventoryMovement(
                ingredient_id=ingredient.id,
                movement_type=StockMovementType.RESTOCK,
                quantity=ingredient.current_stock,
                note="Initial stock",
            )
        )
    db.commit()
    db.refresh(ingredient)
    return ingredient


@router.put("/ingredients/{ingredient_id}", response_model=IngredientOut)
def update_ingredient(
    ingredient_id: int, payload: IngredientUpdate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    ingredient = db.get(Ingredient, ingredient_id)
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found.")
    _authorize_restaurant(db, ingredient.restaurant_id, user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(ingredient, field, value)
    db.commit()
    db.refresh(ingredient)
    return ingredient


@router.delete("/ingredients/{ingredient_id}", status_code=204)
def delete_ingredient(ingredient_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    ingredient = db.get(Ingredient, ingredient_id)
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found.")
    _authorize_restaurant(db, ingredient.restaurant_id, user)
    db.delete(ingredient)
    db.commit()
    return None


@router.post("/ingredients/{ingredient_id}/movements", response_model=IngredientOut, status_code=201)
def record_stock_movement(
    ingredient_id: int, payload: StockMovementCreate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    """MODULE 24: Low Stock Alerts are derived live from current_stock vs low_stock_threshold (see is_low_stock)."""
    ingredient = db.get(Ingredient, ingredient_id)
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found.")
    _authorize_restaurant(db, ingredient.restaurant_id, user)

    if payload.movement_type in (StockMovementType.DEDUCTION, StockMovementType.WASTAGE):
        ingredient.current_stock = max(
            0.0, ingredient.current_stock - payload.quantity)
    else:
        ingredient.current_stock += payload.quantity

    db.add(InventoryMovement(ingredient_id=ingredient_id, **payload.model_dump()))
    db.commit()
    db.refresh(ingredient)
    return ingredient


@router.get("/ingredients/{ingredient_id}/movements", response_model=List[StockMovementOut])
def list_movements(ingredient_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    """MODULE 24: Inventory Reports."""
    ingredient = db.get(Ingredient, ingredient_id)
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found.")
    _authorize_restaurant(db, ingredient.restaurant_id, user)
    return (
        db.query(InventoryMovement)
        .filter(InventoryMovement.ingredient_id == ingredient_id)
        .order_by(InventoryMovement.created_at.desc())
        .all()
    )


@router.get("/restaurants/{restaurant_id}/ingredients/restock-suggestions")
def auto_restock_suggestions(restaurant_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    """MODULE 24: Auto Restock Suggestions -- suggests topping back up to 3x the low-stock threshold."""
    _authorize_restaurant(db, restaurant_id, user)
    low_stock = [i for i in db.query(Ingredient).filter(
        Ingredient.restaurant_id == restaurant_id).all() if i.is_low_stock]
    return [
        {
            "ingredient_id": i.id,
            "name": i.name,
            "current_stock": i.current_stock,
            "low_stock_threshold": i.low_stock_threshold,
            "suggested_restock_quantity": round(max(i.low_stock_threshold * 3 - i.current_stock, i.low_stock_threshold), 2),
            "unit": i.unit,
            "supplier_name": i.supplier_name,
        }
        for i in low_stock
    ]


# ---------- MODULE 39: Expiry batch tracking ----------
@router.post("/ingredients/{ingredient_id}/batches", response_model=IngredientBatchOut, status_code=201)
def add_batch(ingredient_id: int, payload: IngredientBatchCreate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    ingredient = db.get(Ingredient, ingredient_id)
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found.")
    _authorize_restaurant(db, ingredient.restaurant_id, user)

    batch = IngredientBatch(ingredient_id=ingredient_id,
                            **payload.model_dump())
    db.add(batch)
    ingredient.current_stock += payload.quantity
    db.add(InventoryMovement(ingredient_id=ingredient_id, movement_type=StockMovementType.RESTOCK,
           quantity=payload.quantity, note=f"Batch received, expires {payload.expiry_date}"))
    db.commit()
    db.refresh(batch)
    return batch


@router.get("/restaurants/{restaurant_id}/ingredients/expiring-soon", response_model=List[IngredientBatchOut])
def expiring_soon(restaurant_id: int, within_days: int = 7, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    """MODULE 39: Expiry Alerts."""
    _authorize_restaurant(db, restaurant_id, user)
    ingredient_ids = [i.id for i in db.query(Ingredient).filter(
        Ingredient.restaurant_id == restaurant_id).all()]
    cutoff = date.today() + timedelta(days=within_days)
    return (
        db.query(IngredientBatch)
        .filter(IngredientBatch.ingredient_id.in_(ingredient_ids), IngredientBatch.expiry_date <= cutoff, IngredientBatch.expiry_date >= date.today())
        .order_by(IngredientBatch.expiry_date)
        .all()
    )


@router.get("/restaurants/{restaurant_id}/inventory-dashboard")
def inventory_dashboard(restaurant_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    """MODULE 39: Inventory Dashboard -- consolidated view of stock health."""
    _authorize_restaurant(db, restaurant_id, user)
    ingredients = db.query(Ingredient).filter(
        Ingredient.restaurant_id == restaurant_id).all()
    low_stock_count = sum(1 for i in ingredients if i.is_low_stock)
    total_value = sum(i.current_stock * i.cost_per_unit for i in ingredients)

    ingredient_ids = [i.id for i in ingredients]
    cutoff = date.today() + timedelta(days=7)
    expiring_count = (
        db.query(IngredientBatch)
        .filter(IngredientBatch.ingredient_id.in_(ingredient_ids), IngredientBatch.expiry_date <= cutoff, IngredientBatch.expiry_date >= date.today())
        .count()
        if ingredient_ids
        else 0
    )

    return {
        "total_ingredients": len(ingredients),
        "low_stock_count": low_stock_count,
        "expiring_soon_count": expiring_count,
        "total_inventory_value": round(total_value, 2),
    }
