from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.support import ComplaintCategory, TicketPriority, TicketStatus


class ComplaintCreate(BaseModel):
    order_id: Optional[int] = None
    category: ComplaintCategory
    description: str


class ComplaintOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    order_id: Optional[int] = None
    category: ComplaintCategory
    description: str
    created_at: datetime


class TicketUpdate(BaseModel):
    status: Optional[TicketStatus] = None
    priority: Optional[TicketPriority] = None
    resolution_note: Optional[str] = None
    assigned_admin_id: Optional[int] = None


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    complaint_id: Optional[int] = None
    subject: str
    status: TicketStatus
    priority: TicketPriority
    assigned_admin_id: Optional[int] = None
    resolution_note: Optional[str] = None
    created_at: datetime
