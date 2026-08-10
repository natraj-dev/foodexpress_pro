
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models.membership import CustomerMembership, MembershipPlan


def get_active_membership(db: Session, customer_id: int) -> Optional[CustomerMembership]:
    membership = (
        db.query(CustomerMembership)
        .filter(CustomerMembership.customer_id == customer_id, CustomerMembership.is_active == True)  # noqa: E712
        .first()
    )
    if not membership:
        return None
    if membership.expires_at < datetime.utcnow():
        membership.is_active = False
        return None
    return membership
