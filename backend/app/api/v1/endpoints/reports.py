"""
MODULE 25 - Reports & Analytics (Sales/Restaurant/Delivery/Customer Reports, Export PDF/Excel/CSV)
"""
from __future__ import annotations

import os
from datetime import datetime, time
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, require_admin
from app.models.analytics import Report
from app.models.delivery import Delivery, DeliveryStatus
from app.models.order import Order, OrderStatus
from app.models.restaurant import Restaurant
from app.models.user import Customer, DeliveryPartner, RestaurantOwner, User, UserRole
from app.db.session import get_db
from app.schemas.analytics import ReportOut, ReportRequest
from app.services.report_service import export_report

router = APIRouter(prefix="/reports", tags=["Reports & Analytics"])

MEDIA_TYPES = {"csv": "text/csv",
               "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "pdf": "application/pdf"}


def _date_bounds(period_start, period_end):
    start = datetime.combine(period_start, time.min)
    end = datetime.combine(period_end, time.max)
    return start, end


@router.post("/generate", response_model=ReportOut, status_code=201)
def generate_report(payload: ReportRequest, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    if user.role not in (UserRole.ADMIN, UserRole.RESTAURANT_OWNER):
        raise HTTPException(
            status_code=403, detail="Only admins and restaurant owners can generate reports.")

    start, end = _date_bounds(payload.period_start, payload.period_end)
    restaurant_id = payload.restaurant_id

    if user.role == UserRole.RESTAURANT_OWNER:
        owner = db.query(RestaurantOwner).filter(
            RestaurantOwner.user_id == user.id).first()
        owned_ids = [r.id for r in db.query(Restaurant).filter(
            Restaurant.owner_id == owner.id).all()] if owner else []
        if restaurant_id and restaurant_id not in owned_ids:
            raise HTTPException(
                status_code=403, detail="You do not manage this restaurant.")
        if not restaurant_id and owned_ids:
            restaurant_id = owned_ids[0]

    headers: List[str] = []
    rows: List[list] = []
    title = f"{payload.report_type.value.title()} Report"

    if payload.report_type.value == "SALES":
        query = db.query(Order).filter(Order.created_at >=
                                       start, Order.created_at <= end)
        if restaurant_id:
            query = query.filter(Order.restaurant_id == restaurant_id)
        headers = ["Order #", "Date", "Restaurant ID", "Status",
                   "Subtotal", "Tax", "Delivery Fee", "Discount", "Total"]
        rows = [
            [o.order_number, o.created_at.strftime("%Y-%m-%d %H:%M"), o.restaurant_id, o.status.value,
             o.subtotal, o.tax_amount, o.delivery_fee, o.discount_amount, o.total_amount]
            for o in query.order_by(Order.created_at).all()
        ]

    elif payload.report_type.value == "RESTAURANT":
        query = db.query(Restaurant)
        if restaurant_id:
            query = query.filter(Restaurant.id == restaurant_id)
        headers = ["Restaurant", "City", "Status", "Avg Rating",
                   "Total Reviews", "Total Orders", "Total Revenue"]
        for r in query.all():
            orders = db.query(Order).filter(
                Order.restaurant_id == r.id, Order.created_at >= start, Order.created_at <= end)
            total_orders = orders.count()
            total_revenue = sum(
                o.total_amount for o in orders if o.status != OrderStatus.CANCELLED)
            rows.append([r.name, r.city, r.status.value, r.avg_rating,
                        r.total_reviews, total_orders, round(total_revenue, 2)])

    elif payload.report_type.value == "DELIVERY":
        query = db.query(Delivery).filter(
            Delivery.created_at >= start, Delivery.created_at <= end)
        headers = ["Delivery ID", "Order ID", "Partner ID", "Status",
                   "Distance (km)", "ETA (min)", "Assigned At", "Delivered At"]
        rows = [
            [d.id, d.order_id, d.partner_id, d.status.value, d.distance_km,
                d.estimated_minutes, d.assigned_at, d.delivered_at]
            for d in query.all()
        ]

    elif payload.report_type.value == "CUSTOMER":
        headers = ["Customer ID", "Name", "Email",
                   "Loyalty Points", "Total Orders", "Total Spend"]
        for c in db.query(Customer).all():
            orders = db.query(Order).filter(
                Order.customer_id == c.id, Order.created_at >= start, Order.created_at <= end)
            total_orders = orders.count()
            total_spend = sum(
                o.total_amount for o in orders if o.status != OrderStatus.CANCELLED)
            if total_orders == 0:
                continue
            rows.append([c.id, c.user.full_name, c.user.email,
                        c.loyalty_points, total_orders, round(total_spend, 2)])

    elif payload.report_type.value == "INVENTORY":
        from app.models.inventory import Ingredient
        query = db.query(Ingredient)
        if restaurant_id:
            query = query.filter(Ingredient.restaurant_id == restaurant_id)
        headers = ["Ingredient", "Unit", "Current Stock",
                   "Low Stock Threshold", "Supplier", "Cost/Unit"]
        rows = [[i.name, i.unit, i.current_stock, i.low_stock_threshold,
                 i.supplier_name, i.cost_per_unit] for i in query.all()]

    file_path = export_report(
        payload.report_format.value, payload.report_type.value, headers, rows, title)

    report = Report(
        generated_by_user_id=user.id,
        report_type=payload.report_type,
        report_format=payload.report_format,
        period_start=payload.period_start,
        period_end=payload.period_end,
        file_path=file_path,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("", response_model=List[ReportOut])
def list_my_reports(user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    if user.role == UserRole.ADMIN:
        return db.query(Report).order_by(Report.created_at.desc()).limit(100).all()
    return db.query(Report).filter(Report.generated_by_user_id == user.id).order_by(Report.created_at.desc()).limit(100).all()


@router.get("/{report_id}/download")
def download_report(report_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")
    if report.generated_by_user_id != user.id and user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=403, detail="You do not have access to this report.")
    if not os.path.exists(report.file_path):
        raise HTTPException(
            status_code=404, detail="Report file is no longer available.")

    ext = report.file_path.rsplit(".", 1)[-1]
    filename = os.path.basename(report.file_path)
    return FileResponse(report.file_path, media_type=MEDIA_TYPES.get(ext, "application/octet-stream"), filename=filename)
