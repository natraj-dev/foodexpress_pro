
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import require_restaurant_owner
from app.db.session import get_db
from app.models.order import Order
from app.models.restaurant import Restaurant, RestaurantBranch
from app.models.user import RestaurantOwner, User, UserRole
from app.schemas.restaurant import BranchCreate, BranchOut, BranchUpdate

router = APIRouter(
    prefix="/restaurants/{restaurant_id}/branches", tags=["Multi-Branch Management"])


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


@router.get("", response_model=List[BranchOut])
def list_branches(restaurant_id: int, db: Session = Depends(get_db)):
    return db.query(RestaurantBranch).filter(RestaurantBranch.restaurant_id == restaurant_id).all()


@router.post("", response_model=BranchOut, status_code=201)
def create_branch(
    restaurant_id: int, payload: BranchCreate, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    _authorize_restaurant(db, restaurant_id, user)
    branch = RestaurantBranch(
        restaurant_id=restaurant_id, **payload.model_dump())
    db.add(branch)
    db.commit()
    db.refresh(branch)
    return branch


@router.put("/{branch_id}", response_model=BranchOut)
def update_branch(
    restaurant_id: int,
    branch_id: int,
    payload: BranchUpdate,
    user: User = Depends(require_restaurant_owner),
    db: Session = Depends(get_db),
):
    _authorize_restaurant(db, restaurant_id, user)
    branch = db.query(RestaurantBranch).filter(
        RestaurantBranch.id == branch_id, RestaurantBranch.restaurant_id == restaurant_id
    ).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(branch, field, value)
    db.commit()
    db.refresh(branch)
    return branch


@router.delete("/{branch_id}", status_code=204)
def delete_branch(
    restaurant_id: int, branch_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    _authorize_restaurant(db, restaurant_id, user)
    branch = db.query(RestaurantBranch).filter(
        RestaurantBranch.id == branch_id, RestaurantBranch.restaurant_id == restaurant_id
    ).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found.")
    db.delete(branch)
    db.commit()
    return None


@router.get("/{branch_id}/performance")
def branch_performance(
    restaurant_id: int, branch_id: int, user: User = Depends(require_restaurant_owner), db: Session = Depends(get_db)
):
    """MODULE 27: Branch Performance / Branch-wise Orders (centralized management view)."""
    _authorize_restaurant(db, restaurant_id, user)
    branch = db.query(RestaurantBranch).filter(
        RestaurantBranch.id == branch_id, RestaurantBranch.restaurant_id == restaurant_id
    ).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found.")

    stats = (
        db.query(func.count(Order.id), func.coalesce(
            func.sum(Order.total_amount), 0.0))
        .filter(Order.branch_id == branch_id)
        .first()
    )
    total_orders, total_revenue = stats
    return {
        "branch_id": branch_id,
        "branch_name": branch.branch_name,
        "total_orders": total_orders,
        "total_revenue": round(float(total_revenue), 2),
    }
