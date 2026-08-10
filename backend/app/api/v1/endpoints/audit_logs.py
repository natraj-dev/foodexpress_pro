
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.models.audit import AuditCategory, AuditLog
from app.models.user import User
from app.db.session import get_db
from app.schemas.analytics import AuditLogOut

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs & Security"])


@router.get("", response_model=List[AuditLogOut])
def list_audit_logs(
    category: Optional[AuditCategory] = None,
    user_id: Optional[int] = None,
    limit: int = Query(200, le=1000),
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    query = db.query(AuditLog)
    if category:
        query = query.filter(AuditLog.category == category)
    if user_id:
        query = query.filter(AuditLog.user_id == user_id)
    return query.order_by(AuditLog.created_at.desc()).limit(limit).all()
