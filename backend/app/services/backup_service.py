
from __future__ import annotations

import json
import os
from datetime import datetime, date, time as time_type
from decimal import Decimal

from sqlalchemy import inspect
from sqlalchemy.orm import Session

from app.models.coupon import Coupon
from app.models.menu import FoodItem, MenuCategory
from app.models.order import Order, OrderItem
from app.models.restaurant import Restaurant
from app.models.user import User

BACKUP_DIR = os.path.join(os.path.dirname(
    os.path.dirname(__file__)), "static", "backups")
os.makedirs(BACKUP_DIR, exist_ok=True)

BACKUP_TABLES = [User, Restaurant, MenuCategory,
                 FoodItem, Order, OrderItem, Coupon]


def _serialize_value(value):
    if isinstance(value, (datetime, date, time_type)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    if hasattr(value, "value"):  # Enum
        return value.value
    return value


def _serialize_row(obj) -> dict:
    mapper = inspect(obj).mapper
    return {col.key: _serialize_value(getattr(obj, col.key)) for col in mapper.column_attrs}


def create_backup(db: Session) -> str:
    payload = {"generated_at": datetime.utcnow().isoformat(), "tables": {}}
    for model in BACKUP_TABLES:
        rows = db.query(model).all()
        payload["tables"][model.__tablename__] = [
            _serialize_row(r) for r in rows]

    filename = f"backup_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    path = os.path.join(BACKUP_DIR, filename)
    with open(path, "w") as f:
        json.dump(payload, f, indent=2, default=str)
    return path


def list_backups() -> list[dict]:
    files = []
    for fn in sorted(os.listdir(BACKUP_DIR), reverse=True):
        if fn.endswith(".json"):
            full_path = os.path.join(BACKUP_DIR, fn)
            files.append({"filename": fn, "size_bytes": os.path.getsize(
                full_path), "created": datetime.fromtimestamp(os.path.getmtime(full_path)).isoformat()})
    return files
