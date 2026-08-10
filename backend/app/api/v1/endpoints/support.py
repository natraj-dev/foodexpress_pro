
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import require_admin, require_customer, get_current_active_user
from app.db.session import get_db
from app.models.notification import NotificationType
from app.models.order import Order
from app.models.support import Complaint, SupportTicket, TicketPriority, TicketStatus
from app.models.user import Customer, User, UserRole
from app.schemas.support import ComplaintCreate, ComplaintOut, TicketOut, TicketUpdate
from app.services.notification_service import notify

router = APIRouter(tags=["Complaints & Support"])


@router.post("/complaints", response_model=ComplaintOut, status_code=201)
def raise_complaint(payload: ComplaintCreate, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    if payload.order_id:
        order = db.get(Order, payload.order_id)
        if not order or order.customer_id != customer.id:
            raise HTTPException(status_code=404, detail="Order not found.")

    complaint = Complaint(customer_id=customer.id, order_id=payload.order_id,
                          category=payload.category, description=payload.description)
    db.add(complaint)
    db.flush()

    priority = TicketPriority.HIGH if payload.category.value in (
        "PAYMENT_ISSUE", "RIDER_BEHAVIOR") else TicketPriority.MEDIUM
    ticket = SupportTicket(
        customer_id=customer.id, complaint_id=complaint.id,
        subject=f"{payload.category.value.replace('_', ' ').title()}" + (
            f" -- Order #{payload.order_id}" if payload.order_id else ""),
        priority=priority,
    )
    db.add(ticket)
    db.commit()
    db.refresh(complaint)
    return complaint


@router.get("/complaints/my", response_model=List[ComplaintOut])
def my_complaints(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    return db.query(Complaint).filter(Complaint.customer_id == customer.id).order_by(Complaint.created_at.desc()).all()


@router.get("/support/tickets/my", response_model=List[TicketOut])
def my_tickets(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    return db.query(SupportTicket).filter(SupportTicket.customer_id == customer.id).order_by(SupportTicket.created_at.desc()).all()


# ---------- Admin: Customer Support Dashboard ----------
@router.get("/support/tickets", response_model=List[TicketOut])
def list_all_tickets(
    status_filter: Optional[TicketStatus] = Query(None, alias="status"),
    priority: Optional[TicketPriority] = None,
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    query = db.query(SupportTicket)
    if status_filter:
        query = query.filter(SupportTicket.status == status_filter)
    if priority:
        query = query.filter(SupportTicket.priority == priority)
    return query.order_by(SupportTicket.created_at.desc()).all()


@router.patch("/support/tickets/{ticket_id}", response_model=TicketOut)
def update_ticket(ticket_id: int, payload: TicketUpdate, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    ticket = db.get(SupportTicket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found.")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(ticket, field, value)
    if payload.status:
        ticket.assigned_admin_id = ticket.assigned_admin_id or user.id

    customer = db.get(Customer, ticket.customer_id)
    if payload.status:
        notify(db, customer.user_id, NotificationType.SYSTEM, "Support ticket update",
               f"Your ticket '{ticket.subject}' is now {payload.status.value.replace('_', ' ').lower()}.")

    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("/support/dashboard")
def support_dashboard(user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 45: Customer Support Dashboard."""
    total = db.query(SupportTicket).count()
    open_count = db.query(SupportTicket).filter(
        SupportTicket.status == TicketStatus.OPEN).count()
    in_progress = db.query(SupportTicket).filter(
        SupportTicket.status == TicketStatus.IN_PROGRESS).count()
    resolved = db.query(SupportTicket).filter(
        SupportTicket.status == TicketStatus.RESOLVED).count()
    urgent = db.query(SupportTicket).filter(SupportTicket.priority ==
                                            TicketPriority.URGENT, SupportTicket.status != TicketStatus.CLOSED).count()
    return {"total_tickets": total, "open": open_count, "in_progress": in_progress, "resolved": resolved, "urgent_open": urgent}
