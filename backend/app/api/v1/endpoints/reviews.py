
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import require_admin, require_customer, require_restaurant_owner
from app.models.delivery import Delivery
from app.models.menu import FoodItem
from app.models.order import Order, OrderStatus
from app.models.restaurant import Restaurant
from app.models.review import Review
from app.models.user import Customer, RestaurantOwner, User
from app.db.session import get_db
from app.schemas.review import ReviewCreate, ReviewOut, ReviewOwnerResponse

router = APIRouter(tags=["Reviews & Ratings"])


@router.post("/reviews", response_model=ReviewOut, status_code=201)
def create_review(payload: ReviewCreate, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.user_id == user.id).first()
    order = db.get(Order, payload.order_id)
    if not order or order.customer_id != customer.id:
        raise HTTPException(status_code=404, detail="Order not found.")
    if order.status != OrderStatus.DELIVERED:
        raise HTTPException(
            status_code=400, detail="You can only review an order after it has been delivered.")
    if order.review:
        raise HTTPException(
            status_code=400, detail="You have already reviewed this order.")

    delivery = db.query(Delivery).filter(Delivery.order_id == order.id).first()
    review = Review(
        order_id=order.id,
        customer_id=customer.id,
        restaurant_id=order.restaurant_id,
        delivery_partner_id=delivery.partner_id if delivery else None,
        restaurant_rating=payload.restaurant_rating,
        food_rating=payload.food_rating,
        delivery_rating=payload.delivery_rating,
        comment=payload.comment,
    )
    db.add(review)
    db.flush()

    # Roll up restaurant average rating
    restaurant = db.get(Restaurant, order.restaurant_id)
    new_total = restaurant.total_reviews + 1
    restaurant.avg_rating = round(
        ((restaurant.avg_rating * restaurant.total_reviews) + payload.restaurant_rating) / new_total, 2)
    restaurant.total_reviews = new_total

    # Roll up food item average ratings for items in this order
    for oi in order.items:
        food_item = db.get(FoodItem, oi.food_item_id)
        if food_item:
            # Simple running average nudge toward the new food rating.
            food_item.avg_rating = round((food_item.avg_rating * 0.8) + (
                payload.food_rating * 0.2), 2) if food_item.avg_rating else payload.food_rating

    # Roll up delivery partner rating
    if delivery and delivery.partner and payload.delivery_rating:
        partner = delivery.partner
        weight = max(partner.total_deliveries, 1)
        partner.rating_avg = round(
            ((partner.rating_avg * weight) + payload.delivery_rating) / (weight + 1), 2)

    db.commit()
    db.refresh(review)
    return review


@router.get("/restaurants/{restaurant_id}/reviews", response_model=List[ReviewOut])
def list_restaurant_reviews(restaurant_id: int, db: Session = Depends(get_db)):
    return db.query(Review).filter(Review.restaurant_id == restaurant_id).order_by(Review.created_at.desc()).all()


@router.post("/reviews/{review_id}/response", response_model=ReviewOut)
def respond_to_review(review_id: int, payload: ReviewOwnerResponse, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)):
    review = db.get(Review, review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found.")
    owner = db.query(RestaurantOwner).filter(
        RestaurantOwner.user_id == user.id).first()
    restaurant = db.get(Restaurant, review.restaurant_id)
    if user.role.value != "ADMIN" and (not owner or restaurant.owner_id != owner.id):
        raise HTTPException(
            status_code=403, detail="You do not manage this restaurant.")
    review.owner_response = payload.owner_response
    db.commit()
    db.refresh(review)
    return review


@router.patch("/reviews/{review_id}/flag", response_model=ReviewOut)
def flag_review(review_id: int, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    """MODULE 15: Review Management -- admin moderation."""
    review = db.get(Review, review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found.")
    review.is_flagged = not review.is_flagged
    db.commit()
    db.refresh(review)
    return review
