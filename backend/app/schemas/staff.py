from __future__ import annotations

from datetime import date, datetime, time
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.staff import AttendanceStatus, StaffRole


class StaffCreate(BaseModel):
    branch_id: Optional[int] = None
    full_name: str = Field(min_length=1, max_length=120)
    role: StaffRole
    phone: Optional[str] = None
    email: Optional[str] = None
    hire_date: date
    hourly_rate: float = 0.0


class StaffUpdate(BaseModel):
    branch_id: Optional[int] = None
    full_name: Optional[str] = None
    role: Optional[StaffRole] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    hourly_rate: Optional[float] = None
    is_active: Optional[bool] = None
    performance_rating: Optional[float] = None


class StaffOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    restaurant_id: int
    branch_id: Optional[int] = None
    full_name: str
    role: StaffRole
    phone: Optional[str] = None
    email: Optional[str] = None
    hire_date: date
    hourly_rate: float
    is_active: bool
    performance_rating: float


class AttendanceMark(BaseModel):
    staff_id: int
    attendance_date: date
    status: AttendanceStatus = AttendanceStatus.PRESENT
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None


class AttendanceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    staff_id: int
    attendance_date: date
    status: AttendanceStatus
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None


class ShiftCreate(BaseModel):
    staff_id: int
    shift_date: date
    start_time: time
    end_time: time
    note: Optional[str] = None


class ShiftOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    staff_id: int
    shift_date: date
    start_time: time
    end_time: time
    note: Optional[str] = None
