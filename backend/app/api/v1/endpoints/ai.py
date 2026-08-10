
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.api.deps import require_customer
from app.models.delivery import Delivery
from app.models.menu import FoodItem
from app.models.order import Order, OrderItem
from app.models.refund import Refund
from app.models.restaurant import Restaurant
from app.models.user import Customer, User
from app.db.session import get_db
from app.schemas.ai import (
    ChatbotRequest,
    ChatbotResponse,
    RecommendationOut,
    SmartSearchOut,
    SmartSearchRequest,
)
from app.services.ollama_service import get_chatbot_reply, get_food_recommendation_narrative, get_smart_search_summary

router = APIRouter(prefix="/ai", tags=["AI Recommendations & Support"])


@router.get("/recommendations", response_model=RecommendationOut)
async def get_recommendations(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()

    query = (
        db.query(FoodItem, Restaurant)
        .join(Restaurant, Restaurant.id == FoodItem.restaurant_id)
        .filter(FoodItem.is_available == True, Restaurant.status == "APPROVED")  # noqa: E712
    )
    if customer and customer.dietary_preference and customer.dietary_preference.upper() in ("VEG", "NON_VEG", "VEGAN", "EGG"):
        query = query.filter(FoodItem.food_type ==
                             customer.dietary_preference.upper())
    if customer and customer.preferred_cuisines:
        cuisines = [c.strip()
                    for c in customer.preferred_cuisines.split(",") if c.strip()]
        if cuisines:
            query = query.filter(
                or_(*[Restaurant.cuisine_types.ilike(f"%{c}%") for c in cuisines]))

    candidates = query.order_by(FoodItem.avg_rating.desc(
    ), FoodItem.total_orders.desc()).limit(15).all()
    personalized = [
        {"food_item_id": fi.id, "name": fi.name, "price": fi.price,
            "restaurant_name": r.name, "restaurant_id": r.id}
        for fi, r in candidates
    ]

    trending_rows = (
        db.query(FoodItem, Restaurant)
        .join(Restaurant, Restaurant.id == FoodItem.restaurant_id)
        .filter(FoodItem.is_available == True, Restaurant.status == "APPROVED")  # noqa: E712
        .order_by(FoodItem.total_orders.desc())
        .limit(8)
        .all()
    )
    trending = [
        {"food_item_id": fi.id, "name": fi.name, "price": fi.price,
            "restaurant_name": r.name, "total_orders": fi.total_orders}
        for fi, r in trending_rows
    ]

    combo_rows = (
        db.query(FoodItem, Restaurant)
        .join(Restaurant, Restaurant.id == FoodItem.restaurant_id)
        .filter(FoodItem.is_combo == True, FoodItem.is_available == True)  # noqa: E712
        .limit(6)
        .all()
    )
    meal_recommendations = [
        {"food_item_id": fi.id, "name": fi.name, "price": fi.price, "restaurant_name": r.name} for fi, r in combo_rows
    ]

    cuisine_rows = db.query(Restaurant.cuisine_types).filter(
        Restaurant.status == "APPROVED").distinct().limit(20).all()
    cuisine_set = set()
    for (types,) in cuisine_rows:
        if types:
            cuisine_set.update(c.strip()
                               for c in types.split(",") if c.strip())

    # Build a short order-history summary for the narrative prompt.
    recent_order_names = (
        db.query(OrderItem.food_item_name)
        .join(Order, Order.id == OrderItem.order_id)
        .filter(Order.customer_id == customer.id if customer else False)
        .order_by(Order.created_at.desc())
        .limit(10)
        .all()
    )
    history_summary = ", ".join(
        n for (n,) in recent_order_names) if recent_order_names else ""

    ai_note = None
    if candidates:
        ai_note = await get_food_recommendation_narrative(
            customer_name=user.full_name,
            dietary_preference=customer.dietary_preference if customer else None,
            preferred_cuisines=customer.preferred_cuisines if customer else None,
            order_history_summary=history_summary,
            candidate_items=personalized,
        )

    return RecommendationOut(
        personalized=personalized,
        trending=trending,
        cuisine_suggestions=sorted(cuisine_set)[:10],
        meal_recommendations=meal_recommendations,
        ai_note=ai_note,
    )


@router.post("/smart-search", response_model=SmartSearchOut)
async def smart_search(payload: SmartSearchRequest, db: Session = Depends(get_db)):
    """MODULE 18: Smart Search -- combines a normal SQL search with an AI-generated one-line gloss."""
    q = f"%{payload.query}%"
    restaurants = (
        db.query(Restaurant)
        .filter(Restaurant.status == "APPROVED", or_(Restaurant.name.ilike(q), Restaurant.cuisine_types.ilike(q)))
        .limit(10)
        .all()
    )
    food_items = (
        db.query(FoodItem)
        .filter(FoodItem.is_available == True, FoodItem.name.ilike(q))  # noqa: E712
        .limit(10)
        .all()
    )

    restaurants_out = [{"id": r.id, "name": r.name, "cuisine_types": r.cuisine_types,
                        "avg_rating": r.avg_rating} for r in restaurants]
    food_items_out = [{"id": f.id, "name": f.name, "price": f.price,
                       "restaurant_id": f.restaurant_id} for f in food_items]

    results_summary = f"{len(restaurants_out)} restaurants and {len(food_items_out)} dishes matched."
    ai_summary = await get_smart_search_summary(payload.query, results_summary)

    return SmartSearchOut(restaurants=restaurants_out, food_items=food_items_out, ai_summary=ai_summary)


@router.post("/chatbot", response_model=ChatbotResponse)
async def chatbot(payload: ChatbotRequest, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    """
    MODULE 19 - AI Customer Support Chatbot: Order Assistance / Delivery Queries / Refund Assistance / FAQ Support.
    Builds an authorized context string from the customer's OWN account data only, then asks
    the local Ollama model to answer using strictly that context.
    """
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    context_lines: List[str] = []

    if payload.order_id:
        order = db.get(Order, payload.order_id)
        if order and customer and order.customer_id == customer.id:
            context_lines.append(
                f"Order {order.order_number}: status={order.status.value}, total=Rs.{order.total_amount:.2f}, "
                f"payment_method={order.payment_method}, is_paid={order.is_paid}."
            )
            delivery = db.query(Delivery).filter(
                Delivery.order_id == order.id).first()
            if delivery:
                context_lines.append(
                    f"Delivery status: {delivery.status.value}, ETA: {delivery.estimated_minutes} minutes.")
            refund = db.query(Refund).filter(
                Refund.order_id == order.id).first()
            if refund:
                context_lines.append(
                    f"Refund status: {refund.status.value}, amount: Rs.{refund.amount:.2f}.")
    else:
        recent_orders = (
            db.query(Order).filter(Order.customer_id == customer.id).order_by(
                Order.created_at.desc()).limit(3).all()
            if customer
            else []
        )
        for o in recent_orders:
            context_lines.append(
                f"Order {o.order_number}: status={o.status.value}, total=Rs.{o.total_amount:.2f}.")

    context_summary = "\n".join(
        context_lines) if context_lines else "No specific order context available."

    reply = await get_chatbot_reply(payload.message, context_summary)
    if not reply:
        reply = (
            "I'm having trouble reaching our AI assistant right now. Please try again in a moment, "
            "or contact support directly and a human agent will help."
        )

    suggested_actions = []
    lowered = payload.message.lower()
    if "refund" in lowered:
        suggested_actions.append("View refund status")
    if "cancel" in lowered:
        suggested_actions.append("Cancel order")
    if "track" in lowered or "where" in lowered:
        suggested_actions.append("Track my order")

    return ChatbotResponse(reply=reply, suggested_actions=suggested_actions)
