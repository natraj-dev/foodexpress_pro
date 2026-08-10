
from __future__ import annotations

import time
from collections import deque
from datetime import datetime, timedelta
from typing import Deque

from sqlalchemy import text
from sqlalchemy.orm import Session

_PROCESS_START = time.time()
_TOTAL_REQUESTS = 0
_TOTAL_ERRORS = 0
_TOTAL_DURATION_MS = 0.0
_RECENT_REQUEST_TIMES: Deque[float] = deque(maxlen=5000)


def record_request(duration_ms: float, is_error: bool) -> None:
    global _TOTAL_REQUESTS, _TOTAL_ERRORS, _TOTAL_DURATION_MS
    _TOTAL_REQUESTS += 1
    _TOTAL_DURATION_MS += duration_ms
    if is_error:
        _TOTAL_ERRORS += 1
    _RECENT_REQUEST_TIMES.append(time.time())


def get_health_snapshot(db: Session) -> dict:
    database_connected = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        database_connected = False

    one_hour_ago = time.time() - 3600
    requests_last_hour = sum(
        1 for t in _RECENT_REQUEST_TIMES if t >= one_hour_ago)
    avg_response = round(_TOTAL_DURATION_MS / _TOTAL_REQUESTS,
                         2) if _TOTAL_REQUESTS else 0.0
    error_rate = round((_TOTAL_ERRORS / _TOTAL_REQUESTS) *
                       100, 2) if _TOTAL_REQUESTS else 0.0

    return {
        "status": "healthy" if database_connected else "degraded",
        "database_connected": database_connected,
        "uptime_seconds": round(time.time() - _PROCESS_START, 1),
        "total_requests": _TOTAL_REQUESTS,
        "total_errors": _TOTAL_ERRORS,
        "error_rate_percent": error_rate,
        "avg_response_ms": avg_response,
        "requests_last_hour": requests_last_hour,
    }


def find_login_anomalies(db: Session, since_hours: int = 24, threshold: int = 5) -> list[dict]:
    """MODULE 50: Security Alerts -- repeated failed logins for the same email in a short window."""
    from app.models.audit import AuditCategory, AuditLog

    since = datetime.utcnow() - timedelta(hours=since_hours)
    rows = (
        db.query(AuditLog)
        .filter(AuditLog.category == AuditCategory.LOGIN, AuditLog.action == "LOGIN_FAILED", AuditLog.created_at >= since)
        .all()
    )
    counts: dict[str, dict] = {}
    for row in rows:
        key = row.details or "unknown"
        entry = counts.setdefault(
            key, {"identifier": key, "failed_attempts": 0, "last_attempt": row.created_at})
        entry["failed_attempts"] += 1
        if row.created_at > entry["last_attempt"]:
            entry["last_attempt"] = row.created_at

    return sorted([v for v in counts.values() if v["failed_attempts"] >= threshold], key=lambda x: x["failed_attempts"], reverse=True)
