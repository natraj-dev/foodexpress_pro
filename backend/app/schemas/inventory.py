from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.inventory import StockMovementType


class IngredientCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    unit: str = "units"
    current_stock: float = 0.0
    low_stock_threshold: float = 5.0
    supplier_name: Optional[str] = None
    supplier_contact: Optional[str] = None
    cost_per_unit: float = 0.0


class IngredientUpdate(BaseModel):
    name: Optional[str] = None
    unit: Optional[str] = None
    low_stock_threshold: Optional[float] = None
    supplier_name: Optional[str] = None
    supplier_contact: Optional[str] = None
    cost_per_unit: Optional[float] = None


class IngredientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    restaurant_id: int
    name: str
    unit: str
    current_stock: float
    low_stock_threshold: float
    supplier_name: Optional[str] = None
    supplier_contact: Optional[str] = None
    cost_per_unit: float
    is_low_stock: bool


# ---------- MODULE 39: Expiry batch tracking ----------
class IngredientBatchCreate(BaseModel):
    quantity: float = Field(gt=0)
    expiry_date: date
    received_date: date = Field(default_factory=date.today)


class IngredientBatchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ingredient_id: int
    quantity: float
    expiry_date: date
    received_date: date


class StockMovementCreate(BaseModel):
    movement_type: StockMovementType
    quantity: float = Field(gt=0)
    note: Optional[str] = None


class StockMovementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ingredient_id: int
    movement_type: StockMovementType
    quantity: float
    note: Optional[str] = None
