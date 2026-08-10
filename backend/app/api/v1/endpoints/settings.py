
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.models.audit import AuditCategory
from app.models.user import User
from app.db.session import get_db
from app.schemas.settings import PlatformSettingsOut, PlatformSettingsUpdate
from app.services.audit_service import log_action
from app.services.settings_service import get_settings_row

router = APIRouter(prefix="/settings", tags=["System Settings"])


@router.get("/public")
def get_public_settings(db: Session = Depends(get_db)):
    """Non-sensitive subset any unauthenticated visitor may see (e.g. footer, checkout tax note)."""
    row = get_settings_row(db)
    return {
        "platform_name": row.platform_name,
        "support_email": row.support_email,
        "support_phone": row.support_phone,
        "tax_percent": row.tax_percent,
        "delivery_base_fee": row.delivery_base_fee,
        "delivery_per_km_fee": row.delivery_per_km_fee,
        "free_delivery_above": row.free_delivery_above,
        "cod_enabled": row.cod_enabled,
        "maintenance_mode": row.maintenance_mode,
    }


@router.get("", response_model=PlatformSettingsOut)
def get_settings(user: User = Depends(require_admin), db: Session = Depends(get_db)):
    return get_settings_row(db)


@router.put("", response_model=PlatformSettingsOut)
def update_settings(payload: PlatformSettingsUpdate, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    row = get_settings_row(db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(row, field, value)
    log_action(db, AuditCategory.ADMIN_ACTION,
               "PLATFORM_SETTINGS_UPDATED", user_id=user.id)
    db.commit()
    db.refresh(row)
    return row
