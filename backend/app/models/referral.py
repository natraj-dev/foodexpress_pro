
from __future__ import annotations

import enum
from typing import Optional

from sqlalchemy import Enum, Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class ReferralStatus(str, enum.Enum):
    PENDING = "PENDING"          # referred user signed up, hasn't ordered yet
    # referred user completed their first order, both sides rewarded
    REWARDED = "REWARDED"


class Referral(Base, TimestampMixin):
    __tablename__ = "referrals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    referrer_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True)
    referred_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), unique=True, nullable=False)
    status: Mapped[ReferralStatus] = mapped_column(
        Enum(ReferralStatus), default=ReferralStatus.PENDING)
    reward_amount: Mapped[float] = mapped_column(Float, default=0.0)

    referrer: Mapped["User"] = relationship(foreign_keys=[referrer_user_id])
    referred: Mapped["User"] = relationship(foreign_keys=[referred_user_id])
