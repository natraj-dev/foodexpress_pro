
from __future__ import annotations

from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db.session import get_db
from app.models.marketing import CampaignStatus, MarketingCampaign
from app.models.user import User
from app.schemas.marketing import CampaignCreate, CampaignOut
from app.services.scheduler_service import dispatch_campaign

router = APIRouter(prefix="/marketing-campaigns", tags=["Marketing Campaigns"])


@router.post("", response_model=CampaignOut, status_code=201)
def create_campaign(payload: CampaignCreate, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    campaign = MarketingCampaign(
        created_by_admin_id=user.id, title=payload.title, message=payload.message,
        channel=payload.channel, target_segment=payload.target_segment, scheduled_at=payload.scheduled_at,
        status=CampaignStatus.SCHEDULED if payload.scheduled_at else CampaignStatus.DRAFT,
    )
    db.add(campaign)
    db.flush()

    if not payload.scheduled_at:
        # MODULE 46: send immediately
        dispatch_campaign(db, campaign)

    db.commit()
    db.refresh(campaign)
    return campaign


@router.get("", response_model=List[CampaignOut])
def list_campaigns(user: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(MarketingCampaign).order_by(MarketingCampaign.created_at.desc()).all()


@router.post("/{campaign_id}/send-now", response_model=CampaignOut)
def send_campaign_now(campaign_id: int, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    campaign = db.get(MarketingCampaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found.")
    if campaign.status == CampaignStatus.SENT:
        raise HTTPException(
            status_code=400, detail="This campaign has already been sent.")
    dispatch_campaign(db, campaign)
    db.commit()
    db.refresh(campaign)
    return campaign


@router.delete("/{campaign_id}", status_code=204)
def cancel_campaign(campaign_id: int, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    campaign = db.get(MarketingCampaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found.")
    if campaign.status == CampaignStatus.SENT:
        raise HTTPException(
            status_code=400, detail="Cannot cancel a campaign that has already been sent.")
    campaign.status = CampaignStatus.CANCELLED
    db.commit()
    return None
