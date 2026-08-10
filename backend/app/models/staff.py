
from __future__ import annotations

import enum
from datetime import date as date_type, datetime, time as time_type
from typing import List, Optional

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class StaffRole(str, enum.Enum):
    MANAGER = "MANAGER"
    CHEF = "CHEF"
    KITCHEN_HELPER = "KITCHEN_HELPER"
    WAITER = "WAITER"
    CASHIER = "CASHIER"
    DELIVERY_COORDINATOR = "DELIVERY_COORDINATOR"


class AttendanceStatus(str, enum.Enum):
    PRESENT = "PRESENT"
    ABSENT = "ABSENT"
    LEAVE = "LEAVE"
    HALF_DAY = "HALF_DAY"


class Staff(Base, TimestampMixin):
    __tablename__ = "staff"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"), nullable=False, index=True)
    branch_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("restaurant_branches.id"), nullable=True)

    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[StaffRole] = mapped_column(Enum(StaffRole), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(190), nullable=True)
    hire_date: Mapped[date_type] = mapped_column(Date, nullable=False)
    hourly_rate: Mapped[float] = mapped_column(Float, default=0.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    performance_rating: Mapped[float] = mapped_column(
        Float, default=5.0)  # 1-5, updated manually by the manager

    attendance_records: Mapped[List["StaffAttendance"]] = relationship(
        back_populates="staff", cascade="all, delete-orphan")
    shifts: Mapped[List["StaffShift"]] = relationship(
        back_populates="staff", cascade="all, delete-orphan")


class StaffAttendance(Base, TimestampMixin):
    __tablename__ = "staff_attendance"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    staff_id: Mapped[int] = mapped_column(
        ForeignKey("staff.id"), nullable=False, index=True)
    attendance_date: Mapped[date_type] = mapped_column(Date, nullable=False)
    status: Mapped[AttendanceStatus] = mapped_column(
        Enum(AttendanceStatus), default=AttendanceStatus.PRESENT)
    check_in_time: Mapped[Optional[datetime]
                          ] = mapped_column(DateTime, nullable=True)
    check_out_time: Mapped[Optional[datetime]
                           ] = mapped_column(DateTime, nullable=True)

    staff: Mapped["Staff"] = relationship(back_populates="attendance_records")


class StaffShift(Base, TimestampMixin):
    """MODULE 40: Shift Management."""
    __tablename__ = "staff_shifts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    staff_id: Mapped[int] = mapped_column(
        ForeignKey("staff.id"), nullable=False, index=True)
    shift_date: Mapped[date_type] = mapped_column(Date, nullable=False)
    start_time: Mapped[time_type] = mapped_column(Time, nullable=False)
    end_time: Mapped[time_type] = mapped_column(Time, nullable=False)
    note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    staff: Mapped["Staff"] = relationship(back_populates="shifts")
