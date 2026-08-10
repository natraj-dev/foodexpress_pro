
from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.models.audit import AuditCategory, AuditLog


def log_action(
    db: Session,
    category: AuditCategory,
    action: str,
    user_id: Optional[int] = None,
    details: Optional[str] = None,
    ip_address: Optional[str] = None,
) -> AuditLog:
    entry = AuditLog(user_id=user_id, category=category,
                     action=action, details=details, ip_address=ip_address)
    db.add(entry)
    db.flush()
    return entry
