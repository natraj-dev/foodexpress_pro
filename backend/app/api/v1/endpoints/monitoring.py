
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.monitoring import SecurityAlertOut, SystemHealthOut
from app.services.backup_service import create_backup, list_backups
from app.services.monitoring_service import find_login_anomalies, get_health_snapshot

router = APIRouter(prefix="/monitoring",
                   tags=["Platform Monitoring & Security"])


@router.get("/health", response_model=SystemHealthOut)
def system_health(user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 50: API Monitoring / Server Health Monitoring."""
    return get_health_snapshot(db)


@router.get("/security-alerts", response_model=List[SecurityAlertOut])
def security_alerts(since_hours: int = 24, threshold: int = 5, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 50: Security Alerts -- repeated failed logins in a short window."""
    return find_login_anomalies(db, since_hours=since_hours, threshold=threshold)


@router.post("/backup", status_code=201)
def trigger_backup(user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 50: Backup & Recovery -- exports core tables to a timestamped JSON snapshot."""
    path = create_backup(db)
    return {"message": "Backup created.", "path": path}


@router.get("/backups")
def get_backups(user: User = Depends(require_admin)):
    return list_backups()
