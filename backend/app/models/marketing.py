
from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class CampaignChannel(str, enum.Enum):
    PUSH = "PUSH"
    EMAIL = "EMAIL"
    SMS = "SMS"


class CampaignSegment(str, enum.Enum):
    ALL_USERS = "ALL_USERS"
    CUSTOMERS = "CUSTOMERS"
    INACTIVE_CUSTOMERS = "INACTIVE_CUSTOMERS"  # no order in the last 30 days
    RESTAURANT_OWNERS = "RESTAURANT_OWNERS"
    DELIVERY_PARTNERS = "DELIVERY_PARTNERS"


class CampaignStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    SCHEDULED = "SCHEDULED"
    SENT = "SENT"
    CANCELLED = "CANCELLED"


class MarketingCampaign(Base, TimestampMixin):
    __tablename__ = "marketing_campaigns"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_by_admin_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False)

    title: Mapped[str] = mapped_column(String(150), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    channel: Mapped[CampaignChannel] = mapped_column(
        Enum(CampaignChannel), default=CampaignChannel.PUSH)
    target_segment: Mapped[CampaignSegment] = mapped_column(
        Enum(CampaignSegment), default=CampaignSegment.ALL_USERS)

    scheduled_at: Mapped[Optional[datetime]
                         ] = mapped_column(DateTime, nullable=True)
    sent_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True)
    status: Mapped[CampaignStatus] = mapped_column(
        Enum(CampaignStatus), default=CampaignStatus.DRAFT, index=True)
    recipient_count: Mapped[int] = mapped_column(Integer, default=0)
