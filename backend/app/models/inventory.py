
from __future__ import annotations

import enum
from datetime import date as date_type
from typing import List, Optional

from sqlalchemy import Date, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class StockMovementType(str, enum.Enum):
    RESTOCK = "RESTOCK"
    DEDUCTION = "DEDUCTION"
    WASTAGE = "WASTAGE"
    ADJUSTMENT = "ADJUSTMENT"


class Ingredient(Base, TimestampMixin):
    __tablename__ = "ingredients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False)

    name: Mapped[str] = mapped_column(String(120), nullable=False)
    unit: Mapped[str] = mapped_column(
        String(20), default="units")  # kg, g, l, ml, units
    current_stock: Mapped[float] = mapped_column(Float, default=0.0)
    low_stock_threshold: Mapped[float] = mapped_column(Float, default=5.0)
    supplier_name: Mapped[Optional[str]] = mapped_column(
        String(150), nullable=True)
    supplier_contact: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True)
    cost_per_unit: Mapped[float] = mapped_column(Float, default=0.0)

    used_in: Mapped[List["FoodItemIngredient"]
                    ] = relationship(back_populates="ingredient")
    movements: Mapped[List["InventoryMovement"]] = relationship(
        back_populates="ingredient", cascade="all, delete-orphan")
    batches: Mapped[List["IngredientBatch"]] = relationship(
        back_populates="ingredient", cascade="all, delete-orphan")

    @property
    def is_low_stock(self) -> bool:
        return self.current_stock <= self.low_stock_threshold


class IngredientBatch(Base, TimestampMixin):
    """MODULE 39: a received batch of stock with its own expiry date, for expiry alerts."""
    __tablename__ = "ingredient_batches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id"), nullable=False, index=True)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    expiry_date: Mapped[date_type] = mapped_column(
        Date, nullable=False, index=True)
    received_date: Mapped[date_type] = mapped_column(Date, nullable=False)

    ingredient: Mapped["Ingredient"] = relationship(back_populates="batches")


class InventoryMovement(Base, TimestampMixin):
    """MODULE 24: Inventory Reports -- an auditable ledger of every stock change."""
    __tablename__ = "inventory_movements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id"), nullable=False)
    movement_type: Mapped[StockMovementType] = mapped_column(
        Enum(StockMovementType), nullable=False)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    ingredient: Mapped["Ingredient"] = relationship(back_populates="movements")
