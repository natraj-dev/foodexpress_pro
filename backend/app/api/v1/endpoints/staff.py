
from __future__ import annotations

from datetime import date as date_type
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import require_restaurant_owner
from app.db.session import get_db
from app.models.restaurant import Restaurant
from app.models.staff import AttendanceStatus, Staff, StaffAttendance, StaffShift
from app.models.user import RestaurantOwner, User, UserRole
from app.schemas.staff import (
    AttendanceMark,
    AttendanceOut,
    ShiftCreate,
    ShiftOut,
    StaffCreate,
    StaffOut,
    StaffUpdate,
)

router = APIRouter(tags=["Staff Management"])


def _authorize_restaurant(db: Session, restaurant_id: int, user: User) -> Restaurant:
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    if user.role != UserRole.ADMIN:
        owner = db.query(RestaurantOwner).filter(
            RestaurantOwner.user_id == user.id).first()
        if not owner or restaurant.owner_id != owner.id:
            raise HTTPException(
                status_code=403, detail="You do not manage this restaurant.")
    return restaurant


def _authorize_staff(db: Session, staff_id: int, user: User) -> Staff:
    staff = db.get(Staff, staff_id)
    if not staff:
        raise HTTPException(status_code=404, detail="Staff member not found.")
    _authorize_restaurant(db, staff.restaurant_id, user)
    return staff


@router.get("/restaurants/{restaurant_id}/staff", response_model=List[StaffOut])
def list_staff(restaurant_id: int, active_only: bool = True, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    _authorize_restaurant(db, restaurant_id, user)
    query = db.query(Staff).filter(Staff.restaurant_id == restaurant_id)
    if active_only:
        query = query.filter(Staff.is_active == True)  # noqa: E712
    return query.all()


@router.post("/restaurants/{restaurant_id}/staff", response_model=StaffOut, status_code=201)
def create_staff(restaurant_id: int, payload: StaffCreate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    _authorize_restaurant(db, restaurant_id, user)
    staff = Staff(restaurant_id=restaurant_id, **payload.model_dump())
    db.add(staff)
    db.commit()
    db.refresh(staff)
    return staff


@router.put("/staff/{staff_id}", response_model=StaffOut)
def update_staff(staff_id: int, payload: StaffUpdate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    staff = _authorize_staff(db, staff_id, user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(staff, field, value)
    db.commit()
    db.refresh(staff)
    return staff


@router.delete("/staff/{staff_id}", status_code=204)
def deactivate_staff(staff_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    staff = _authorize_staff(db, staff_id, user)
    staff.is_active = False
    db.commit()
    return None


# ---------- MODULE 40: Attendance ----------
@router.post("/staff/attendance", response_model=AttendanceOut, status_code=201)
def mark_attendance(payload: AttendanceMark, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    _authorize_staff(db, payload.staff_id, user)
    existing = db.query(StaffAttendance).filter(StaffAttendance.staff_id == payload.staff_id,
                                                StaffAttendance.attendance_date == payload.attendance_date).first()
    if existing:
        for field, value in payload.model_dump(exclude={"staff_id"}).items():
            setattr(existing, field, value)
        db.commit()
        db.refresh(existing)
        return existing

    record = StaffAttendance(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/staff/{staff_id}/attendance", response_model=List[AttendanceOut])
def list_attendance(staff_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    _authorize_staff(db, staff_id, user)
    return db.query(StaffAttendance).filter(StaffAttendance.staff_id == staff_id).order_by(StaffAttendance.attendance_date.desc()).limit(60).all()


@router.get("/restaurants/{restaurant_id}/staff/attendance-summary")
def attendance_summary(restaurant_id: int, on_date: Optional[date_type] = None, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    _authorize_restaurant(db, restaurant_id, user)
    target = on_date or date_type.today()
    staff_ids = [s.id for s in db.query(Staff).filter(Staff.restaurant_id == restaurant_id, Staff.is_active == True).all()]  # noqa: E712
    records = db.query(StaffAttendance).filter(StaffAttendance.staff_id.in_(
        staff_ids), StaffAttendance.attendance_date == target).all()
    marked_ids = {r.staff_id for r in records}
    return {
        "date": target,
        "total_staff": len(staff_ids),
        "present": sum(1 for r in records if r.status == AttendanceStatus.PRESENT),
        "absent": sum(1 for r in records if r.status == AttendanceStatus.ABSENT),
        "on_leave": sum(1 for r in records if r.status == AttendanceStatus.LEAVE),
        "not_marked": len(staff_ids) - len(marked_ids),
    }


# ---------- MODULE 40: Shift Management ----------
@router.post("/staff/shifts", response_model=ShiftOut, status_code=201)
def create_shift(payload: ShiftCreate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    _authorize_staff(db, payload.staff_id, user)
    shift = StaffShift(**payload.model_dump())
    db.add(shift)
    db.commit()
    db.refresh(shift)
    return shift


@router.get("/staff/{staff_id}/shifts", response_model=List[ShiftOut])
def list_shifts(staff_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    _authorize_staff(db, staff_id, user)
    return db.query(StaffShift).filter(StaffShift.staff_id == staff_id).order_by(StaffShift.shift_date.desc()).limit(30).all()


@router.delete("/staff/shifts/{shift_id}", status_code=204)
def delete_shift(shift_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    shift = db.get(StaffShift, shift_id)
    if not shift:
        raise HTTPException(status_code=404, detail="Shift not found.")
    _authorize_staff(db, shift.staff_id, user)
    db.delete(shift)
    db.commit()
    return None
