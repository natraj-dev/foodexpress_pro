from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.menu import FoodType


# ---------- MODULE 6: Categories ----------
class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    display_order: int = 0


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    display_order: Optional[int] = None


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    restaurant_id: int
    name: str
    display_order: int


# ---------- Add-ons ----------
class AddOnCreate(BaseModel):
    name: str
    price: float = 0.0
    is_available: bool = True


class AddOnOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price: float
    is_available: bool


# ---------- MODULE 5: Food Items ----------
class IngredientRequirement(BaseModel):
    ingredient_id: int
    quantity_required: float = 1.0


class FoodItemCreate(BaseModel):
    category_id: int
    name: str = Field(min_length=1, max_length=150)
    description: Optional[str] = None
    price: float = Field(gt=0)
    image_url: Optional[str] = None
    food_type: FoodType = FoodType.VEG
    is_combo: bool = False
    combo_item_ids: Optional[List[int]] = None
    spice_level: Optional[str] = None
    calories: Optional[int] = None
    add_ons: Optional[List[AddOnCreate]] = None
    ingredients: Optional[List[IngredientRequirement]] = None


class FoodItemUpdate(BaseModel):
    category_id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    image_url: Optional[str] = None
    food_type: Optional[FoodType] = None
    is_available: Optional[bool] = None
    is_combo: Optional[bool] = None
    spice_level: Optional[str] = None
    calories: Optional[int] = None


class FoodItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    restaurant_id: int
    category_id: int
    name: str
    description: Optional[str] = None
    price: float
    image_url: Optional[str] = None
    food_type: FoodType
    is_available: bool
    is_combo: bool
    spice_level: Optional[str] = None
    calories: Optional[int] = None
    avg_rating: float
    total_orders: int
    add_ons: List[AddOnOut] = []
