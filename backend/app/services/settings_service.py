
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import settings as env_settings
from app.models.settings import PlatformSettings


def get_settings_row(db: Session) -> PlatformSettings:
    row = db.get(PlatformSettings, 1)
    if row is None:
        row = PlatformSettings(
            id=1,
            tax_percent=env_settings.DEFAULT_TAX_PERCENT,
            delivery_base_fee=env_settings.DEFAULT_DELIVERY_BASE_FEE,
            delivery_per_km_fee=env_settings.DEFAULT_DELIVERY_PER_KM_FEE,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
    return row
