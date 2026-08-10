from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.marketing import CampaignChannel, CampaignSegment, CampaignStatus


class CampaignCreate(BaseModel):
    title: str
    message: str
    channel: CampaignChannel = CampaignChannel.PUSH
    target_segment: CampaignSegment = CampaignSegment.ALL_USERS
    scheduled_at: Optional[datetime] = None  # None = send immediately


class CampaignOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    message: str
    channel: CampaignChannel
    target_segment: CampaignSegment
    scheduled_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    status: CampaignStatus
    recipient_count: int
    created_at: datetime
