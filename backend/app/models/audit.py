
from __future__ import annotations

import enum
from typing import Optional

from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class AuditCategory(str, enum.Enum):
    LOGIN = "LOGIN"
    ORDER_ACTIVITY = "ORDER_ACTIVITY"
    PAYMENT = "PAYMENT"
    ADMIN_ACTION = "ADMIN_ACTION"
    SECURITY = "SECURITY"


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True)
    category: Mapped[AuditCategory] = mapped_column(
        Enum(AuditCategory), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(150), nullable=False)
    details: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(
        String(64), nullable=True)

    user: Mapped[Optional["User"]] = relationship()
