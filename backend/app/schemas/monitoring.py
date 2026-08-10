from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class SystemHealthOut(BaseModel):
    status: str
    database_connected: bool
    uptime_seconds: float
    total_requests: int
    total_errors: int
    error_rate_percent: float
    avg_response_ms: float
    requests_last_hour: int


class FailedRequestOut(BaseModel):
    id: int
    method: str
    path: str
    status_code: int
    duration_ms: float
    client_ip: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class SecurityAlertOut(BaseModel):
    identifier: str  # email or IP
    failed_attempts: int
    last_attempt: datetime
