
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, require_customer
from app.db.session import get_db
from app.models.user import Customer, User
from app.schemas.user import CustomerProfileOut, CustomerProfileUpdate, UserOut, UserProfileUpdate

router = APIRouter(prefix="/users", tags=["User Profile"])


@router.put("/me", response_model=UserOut)
def update_profile(payload: UserProfileUpdate, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


@router.get("/me/customer-profile", response_model=CustomerProfileOut)
def get_customer_profile(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    profile = db.query(Customer).filter(Customer.user_id == user.id).first()
    if not profile:
        raise HTTPException(
            status_code=404, detail="Customer profile not found.")
    return profile


@router.put("/me/customer-profile", response_model=CustomerProfileOut)
def update_customer_profile(
    payload: CustomerProfileUpdate, user: User = Depends(require_customer), db: Session = Depends(get_db)
):
    profile = db.query(Customer).filter(Customer.user_id == user.id).first()
    if not profile:
        raise HTTPException(
            status_code=404, detail="Customer profile not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile
