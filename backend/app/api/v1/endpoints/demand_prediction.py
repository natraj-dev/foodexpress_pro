
from __future__ import annotations

import json
from datetime import date, timedelta
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import require_restaurant_owner
from app.db.session import get_db
from app.models.demand import DemandPrediction
from app.models.restaurant import Restaurant
from app.models.user import RestaurantOwner, User, UserRole
from app.schemas.demand import DemandPredictionOut
from app.services.forecast_service import generate_prediction

router = APIRouter(prefix="/demand-predictions", tags=["AI Demand Prediction"])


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


def _to_out(p: DemandPrediction) -> DemandPredictionOut:
    return DemandPredictionOut(
        id=p.id, restaurant_id=p.restaurant_id, prediction_date=p.prediction_date,
        predicted_orders=p.predicted_orders, predicted_peak_hour=p.predicted_peak_hour,
        top_predicted_items=json.loads(
            p.top_predicted_items) if p.top_predicted_items else [],
        confidence=p.confidence, ai_narrative=p.ai_narrative,
    )


@router.get("/restaurants/{restaurant_id}", response_model=List[DemandPredictionOut])
def list_predictions(restaurant_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    _authorize_restaurant(db, restaurant_id, user)
    rows = db.query(DemandPrediction).filter(DemandPrediction.restaurant_id == restaurant_id).order_by(
        DemandPrediction.prediction_date.desc()).limit(14).all()
    return [_to_out(r) for r in rows]


@router.post("/restaurants/{restaurant_id}/generate", response_model=DemandPredictionOut, status_code=201)
async def generate_now(restaurant_id: int, target_date: date = Query(default=None), user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    """MODULE 38: on-demand forecast generation (in addition to the nightly automatic job)."""
    _authorize_restaurant(db, restaurant_id, user)
    forecast_date = target_date or (date.today() + timedelta(days=1))

    existing = db.query(DemandPrediction).filter(DemandPrediction.restaurant_id ==
                                                 restaurant_id, DemandPrediction.prediction_date == forecast_date).first()
    if existing:
        db.delete(existing)
        db.flush()

    prediction = await generate_prediction(db, restaurant_id, forecast_date)
    db.commit()
    db.refresh(prediction)
    return _to_out(prediction)
