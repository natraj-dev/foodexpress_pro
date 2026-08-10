
from __future__ import annotations

import secrets
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import require_customer, require_restaurant_owner
from app.db.session import get_db
from app.models.notification import NotificationType
from app.models.reservation import ReservationStatus, RestaurantTable, TableReservation
from app.models.restaurant import Restaurant
from app.models.user import Customer, RestaurantOwner, User, UserRole
from app.schemas.reservation import (
    ReservationCreate,
    ReservationOut,
    ReservationStatusUpdate,
    RestaurantTableCreate,
    RestaurantTableOut,
)
from app.services.notification_service import notify

router = APIRouter(tags=["Table Reservations"])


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


# ---------- Restaurant owner: table inventory ----------
@router.get("/restaurants/{restaurant_id}/tables", response_model=List[RestaurantTableOut])
def list_tables(restaurant_id: int, db: Session = Depends(get_db)):
    return db.query(RestaurantTable).filter(RestaurantTable.restaurant_id == restaurant_id, RestaurantTable.is_active == True).all()  # noqa: E712


@router.post("/restaurants/{restaurant_id}/tables", response_model=RestaurantTableOut, status_code=201)
def create_table(restaurant_id: int, payload: RestaurantTableCreate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    _authorize_restaurant(db, restaurant_id, user)
    table = RestaurantTable(restaurant_id=restaurant_id,
                            **payload.model_dump())
    db.add(table)
    db.commit()
    db.refresh(table)
    return table


@router.delete("/restaurants/{restaurant_id}/tables/{table_id}", status_code=204)
def deactivate_table(restaurant_id: int, table_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    _authorize_restaurant(db, restaurant_id, user)
    table = db.query(RestaurantTable).filter(RestaurantTable.id ==
                                             table_id, RestaurantTable.restaurant_id == restaurant_id).first()
    if not table:
        raise HTTPException(status_code=404, detail="Table not found.")
    table.is_active = False
    db.commit()
    return None


# ---------- Customer: book & manage reservations ----------
@router.post("/reservations", response_model=ReservationOut, status_code=201)
def book_reservation(payload: ReservationCreate, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    restaurant = db.get(Restaurant, payload.restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found.")

    if payload.table_id:
        table = db.get(RestaurantTable, payload.table_id)
        if not table or table.restaurant_id != payload.restaurant_id:
            raise HTTPException(
                status_code=400, detail="Invalid table selection.")
        if payload.party_size > table.capacity:
            raise HTTPException(
                status_code=400, detail=f"This table seats up to {table.capacity} guests.")

        # Availability check: no overlapping CONFIRMED/PENDING reservation within a 90-minute window on this table.
        window_start = (datetime.combine(payload.reservation_date,
                        payload.reservation_time) - timedelta(minutes=90)).time()
        window_end = (datetime.combine(payload.reservation_date,
                      payload.reservation_time) + timedelta(minutes=90)).time()
        clashing = (
            db.query(TableReservation)
            .filter(
                TableReservation.table_id == payload.table_id,
                TableReservation.reservation_date == payload.reservation_date,
                TableReservation.status.in_(
                    [ReservationStatus.PENDING, ReservationStatus.CONFIRMED]),
                TableReservation.reservation_time >= window_start,
                TableReservation.reservation_time <= window_end,
            )
            .first()
        )
        if clashing:
            raise HTTPException(
                status_code=400, detail="This table is already booked around that time. Please choose another slot.")

    confirmation_code = secrets.token_hex(4).upper()
    reservation = TableReservation(
        restaurant_id=payload.restaurant_id, table_id=payload.table_id, customer_id=customer.id,
        reservation_date=payload.reservation_date, reservation_time=payload.reservation_time,
        party_size=payload.party_size, special_requests=payload.special_requests,
        confirmation_code=confirmation_code,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation


@router.get("/reservations/my", response_model=List[ReservationOut])
def my_reservations(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    return db.query(TableReservation).filter(TableReservation.customer_id == customer.id).order_by(TableReservation.reservation_date.desc()).all()


@router.patch("/reservations/{reservation_id}/cancel", response_model=ReservationOut)
def cancel_reservation(reservation_id: int, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    reservation = db.query(TableReservation).filter(
        TableReservation.id == reservation_id, TableReservation.customer_id == customer.id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found.")
    reservation.status = ReservationStatus.CANCELLED
    db.commit()
    db.refresh(reservation)
    return reservation


# ---------- Restaurant owner: manage incoming reservations ----------
@router.get("/restaurants/{restaurant_id}/reservations", response_model=List[ReservationOut])
def list_restaurant_reservations(
    restaurant_id: int,
    status_filter: Optional[ReservationStatus] = Query(None, alias="status"),
    user: User = Depends(require_restaurant_owner),
    db: Session = Depends(get_db),
):
    _authorize_restaurant(db, restaurant_id, user)
    query = db.query(TableReservation).filter(
        TableReservation.restaurant_id == restaurant_id)
    if status_filter:
        query = query.filter(TableReservation.status == status_filter)
    return query.order_by(TableReservation.reservation_date, TableReservation.reservation_time).all()


@router.patch("/reservations/{reservation_id}/status", response_model=ReservationOut)
def update_reservation_status(reservation_id: int, payload: ReservationStatusUpdate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    reservation = db.get(TableReservation, reservation_id)
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found.")
    _authorize_restaurant(db, reservation.restaurant_id, user)
    reservation.status = payload.status

    restaurant = db.get(Restaurant, reservation.restaurant_id)
    notify(
        db, reservation.customer.user_id, NotificationType.SYSTEM, "Reservation update",
        f"Your table reservation at {restaurant.name} is now {payload.status.value.lower()}.",
    )
    db.commit()
    db.refresh(reservation)
    return reservation
