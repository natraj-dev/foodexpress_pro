
from __future__ import annotations

import enum
from typing import List, Optional

from sqlalchemy import Boolean, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class FoodType(str, enum.Enum):
    VEG = "VEG"
    NON_VEG = "NON_VEG"
    VEGAN = "VEGAN"
    EGG = "EGG"


class MenuCategory(Base, TimestampMixin):
    """MODULE 6: Starters / Main Course / Desserts / Beverages, etc. (restaurant-defined categories)."""
    __tablename__ = "menu_categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False)
    # e.g. Starters, Main Course, Desserts, Beverages
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, default=0)

    restaurant: Mapped["Restaurant"] = relationship(
        back_populates="menu_categories")
    food_items: Mapped[List["FoodItem"]] = relationship(
        back_populates="category", cascade="all, delete-orphan")


class FoodItem(Base, TimestampMixin):
    __tablename__ = "food_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False)
    category_id: Mapped[int] = mapped_column(
        ForeignKey("menu_categories.id"), nullable=False)

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    image_url: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True)
    food_type: Mapped[FoodType] = mapped_column(
        Enum(FoodType), default=FoodType.VEG)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True)
    is_combo: Mapped[bool] = mapped_column(
        Boolean, default=False)  # MODULE 6: Combo Meals
    combo_item_ids: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True)  # JSON list of item ids in the combo
    spice_level: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True)
    calories: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    avg_rating: Mapped[float] = mapped_column(Float, default=0.0)
    # feeds "Popular Food Items" / "Trending Foods"
    total_orders: Mapped[int] = mapped_column(Integer, default=0)

    restaurant: Mapped["Restaurant"] = relationship(
        back_populates="food_items")
    category: Mapped["MenuCategory"] = relationship(
        back_populates="food_items")
    add_ons: Mapped[List["AddOn"]] = relationship(
        back_populates="food_item", cascade="all, delete-orphan")
    ingredients: Mapped[List["FoodItemIngredient"]] = relationship(
        back_populates="food_item", cascade="all, delete-orphan")


class AddOn(Base, TimestampMixin):
    """MODULE 6: Add-ons (e.g. extra cheese, extra shot)."""
    __tablename__ = "add_ons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    food_item_id: Mapped[int] = mapped_column(
        ForeignKey("food_items.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(Float, default=0.0)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True)

    food_item: Mapped["FoodItem"] = relationship(back_populates="add_ons")


class FoodItemIngredient(Base):
    """Association: which ingredients (and how much) a food item consumes -> drives auto stock deduction."""
    __tablename__ = "food_item_ingredients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    food_item_id: Mapped[int] = mapped_column(
        ForeignKey("food_items.id"), nullable=False)
    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id"), nullable=False)
    quantity_required: Mapped[float] = mapped_column(Float, default=1.0)

    food_item: Mapped["FoodItem"] = relationship(back_populates="ingredients")
    ingredient: Mapped["Ingredient"] = relationship(back_populates="used_in")
