
from __future__ import annotations

import json
from collections import Counter
from datetime import date, datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app.models.demand import DemandPrediction
from app.models.order import Order, OrderItem, OrderStatus
from app.models.restaurant import Restaurant
from app.services.ollama_service import get_demand_forecast_narrative

LOOKBACK_WEEKS = 8


async def generate_prediction(db: Session, restaurant_id: int, target_date: date) -> DemandPrediction:
    target_weekday = target_date.weekday()
    window_start = datetime.combine(
        target_date - timedelta(weeks=LOOKBACK_WEEKS), datetime.min.time())
    window_end = datetime.combine(target_date, datetime.min.time())

    same_weekday_orders = (
        db.query(Order)
        .filter(
            Order.restaurant_id == restaurant_id,
            Order.created_at >= window_start,
            Order.created_at < window_end,
            Order.status != OrderStatus.CANCELLED,
        )
        .all()
    )
    same_weekday_orders = [
        o for o in same_weekday_orders if o.created_at.weekday() == target_weekday]

    weeks_seen = {o.created_at.date() for o in same_weekday_orders}
    weeks_of_history = max(len(weeks_seen), 1)
    predicted_orders = int(round(len(same_weekday_orders) / weeks_of_history))

    hour_counter = Counter(o.created_at.hour for o in same_weekday_orders)
    peak_hour = hour_counter.most_common(1)[0][0] if hour_counter else None

    item_counter = Counter()
    order_ids = [o.id for o in same_weekday_orders]
    if order_ids:
        items = db.query(OrderItem).filter(
            OrderItem.order_id.in_(order_ids)).all()
        for it in items:
            item_counter[it.food_item_name] += it.quantity
    top_items = [{"name": name, "score": qty}
                 for name, qty in item_counter.most_common(5)]

    confidence = min(1.0, weeks_of_history / LOOKBACK_WEEKS)

    narrative = None
    restaurant = db.get(Restaurant, restaurant_id)
    if restaurant and predicted_orders > 0:
        weekday_name = target_date.strftime("%A")
        items_text = ", ".join(i["name"]
                               for i in top_items[:3]) or "no clear favorites yet"
        forecast_summary = (
            f"Forecast day: {weekday_name}, {target_date.isoformat()}. "
            f"Predicted orders: {predicted_orders} (based on {weeks_of_history} past {weekday_name}s). "
            f"Predicted peak hour: {peak_hour if peak_hour is not None else 'unclear'}:00. "
            f"Likely popular items: {items_text}."
        )
        narrative = await get_demand_forecast_narrative(restaurant.name, forecast_summary)

    prediction = DemandPrediction(
        restaurant_id=restaurant_id,
        prediction_date=target_date,
        predicted_orders=predicted_orders,
        predicted_peak_hour=peak_hour,
        top_predicted_items=json.dumps(top_items),
        confidence=round(confidence, 2),
        ai_narrative=narrative,
    )
    db.add(prediction)
    return prediction
