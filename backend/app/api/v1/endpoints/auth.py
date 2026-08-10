
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.security import (
    create_access_token,
    create_refresh_token,
    create_special_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.db.session import get_db
from app.models.audit import AuditCategory
from app.models.user import Customer, DeliveryPartner, RestaurantOwner, User, UserRole
from app.schemas.user import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    RefreshTokenRequest,
    ResetPasswordRequest,
    Token,
    UserLogin,
    UserOut,
    UserRegister,
    VerifyEmailRequest,
)
from app.services.audit_service import log_action
from app.utils.mailer import send_password_reset_email, send_verification_email

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, request: Request, db: Session = Depends(get_db)):
    existing = db.query(User).filter(
        User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(
            status_code=400, detail="An account with this email already exists.")

    if payload.phone:
        phone_taken = db.query(User).filter(
            User.phone == payload.phone).first()
        if phone_taken:
            raise HTTPException(
                status_code=400, detail="An account with this phone number already exists.")

    user = User(
        full_name=payload.full_name,
        email=payload.email.lower(),
        phone=payload.phone,
        hashed_password=hash_password(payload.password),
        role=payload.role,
    )
    db.add(user)
    db.flush()

    # Create the role-specific profile row (MODULE 1: Role-Based Access Control)
    if payload.role == UserRole.CUSTOMER:
        from app.services.referral_service import generate_referral_code

        customer = Customer(
            user_id=user.id, referral_code=generate_referral_code(db))
        if payload.referral_code:
            referrer_customer = db.query(Customer).filter(
                Customer.referral_code == payload.referral_code.strip().upper()).first()
            if referrer_customer and referrer_customer.user_id != user.id:
                customer.referred_by_code = referrer_customer.referral_code
        db.add(customer)
        db.flush()
        if customer.referred_by_code:
            from app.models.referral import Referral
            db.add(Referral(referrer_user_id=referrer_customer.user_id,
                   referred_user_id=user.id))
    elif payload.role == UserRole.RESTAURANT_OWNER:
        db.add(RestaurantOwner(user_id=user.id))
    elif payload.role == UserRole.DELIVERY_PARTNER:
        db.add(
            DeliveryPartner(
                user_id=user.id,
                vehicle_type=payload.vehicle_type,
                vehicle_number=payload.vehicle_number,
            )
        )
    # ADMIN accounts are seeded directly in the DB / by an existing admin, not via public registration.
    elif payload.role == UserRole.ADMIN:
        raise HTTPException(
            status_code=403, detail="Admin accounts cannot be self-registered.")

    # Every user gets a wallet (MODULE 13)
    from app.models.payment import Wallet
    db.add(Wallet(user_id=user.id, balance=0.0))

    verification_token = create_special_token(
        user.id, purpose="verify_email", minutes=60 * 24)
    send_verification_email(user.email, verification_token)

    log_action(db, AuditCategory.SECURITY, "USER_REGISTERED",
               user_id=user.id, ip_address=_client_ip(request))
    db.commit()
    db.refresh(user)

    access = create_access_token(user.id, user.role.value)
    refresh = create_refresh_token(user.id)
    return Token(access_token=access, refresh_token=refresh, user=UserOut.model_validate(user))


@router.post("/login", response_model=Token)
def login(payload: UserLogin, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        log_action(db, AuditCategory.LOGIN, "LOGIN_FAILED",
                   details=payload.email, ip_address=_client_ip(request))
        db.commit()
        raise HTTPException(
            status_code=401, detail="Incorrect email or password.")

    if not user.is_active:
        raise HTTPException(
            status_code=403, detail="This account has been deactivated. Contact support.")

    user.last_login_at = datetime.utcnow()
    log_action(db, AuditCategory.LOGIN, "LOGIN_SUCCESS",
               user_id=user.id, ip_address=_client_ip(request))
    db.commit()
    db.refresh(user)

    access = create_access_token(user.id, user.role.value)
    refresh = create_refresh_token(user.id)
    return Token(access_token=access, refresh_token=refresh, user=UserOut.model_validate(user))


@router.post("/refresh", response_model=Token)
def refresh_token(payload: RefreshTokenRequest, db: Session = Depends(get_db)):
    data = decode_token(payload.refresh_token)
    if not data or data.get("type") != "refresh":
        raise HTTPException(
            status_code=401, detail="Invalid or expired refresh token.")

    user = db.get(User, int(data["sub"]))
    if not user or not user.is_active:
        raise HTTPException(
            status_code=401, detail="Account not found or inactive.")

    access = create_access_token(user.id, user.role.value)
    refresh = create_refresh_token(user.id)
    return Token(access_token=access, refresh_token=refresh, user=UserOut.model_validate(user))


@router.post("/forgot-password", status_code=status.HTTP_200_OK)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    # Always return 200 regardless of whether the email exists, to avoid account enumeration.
    if user:
        token = create_special_token(
            user.id, purpose="reset_password", minutes=30)
        send_password_reset_email(user.email, token)
    return {"message": "If that email is registered, a password reset link has been sent."}


@router.post("/reset-password", status_code=status.HTTP_200_OK)
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    data = decode_token(payload.token)
    if not data or data.get("purpose") != "reset_password":
        raise HTTPException(
            status_code=400, detail="Invalid or expired reset token.")

    user = db.get(User, int(data["sub"]))
    if not user:
        raise HTTPException(status_code=404, detail="Account not found.")

    user.hashed_password = hash_password(payload.new_password)
    log_action(db, AuditCategory.SECURITY, "PASSWORD_RESET", user_id=user.id)
    db.commit()
    return {"message": "Password updated successfully. You may now log in."}


@router.post("/verify-email", status_code=status.HTTP_200_OK)
def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)):
    data = decode_token(payload.token)
    if not data or data.get("purpose") != "verify_email":
        raise HTTPException(
            status_code=400, detail="Invalid or expired verification token.")

    user = db.get(User, int(data["sub"]))
    if not user:
        raise HTTPException(status_code=404, detail="Account not found.")

    user.is_email_verified = True
    db.commit()
    return {"message": "Email verified successfully."}


@router.post("/resend-verification", status_code=status.HTTP_200_OK)
def resend_verification(user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    if user.is_email_verified:
        return {"message": "Your email is already verified."}
    token = create_special_token(
        user.id, purpose="verify_email", minutes=60 * 24)
    send_verification_email(user.email, token)
    return {"message": "Verification email sent."}


@router.post("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    payload: ChangePasswordRequest, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)
):
    if not verify_password(payload.current_password, user.hashed_password):
        raise HTTPException(
            status_code=400, detail="Current password is incorrect.")
    user.hashed_password = hash_password(payload.new_password)
    log_action(db, AuditCategory.SECURITY, "PASSWORD_CHANGED", user_id=user.id)
    db.commit()
    return {"message": "Password changed successfully."}


@router.get("/me", response_model=UserOut)
def get_me(user: User = Depends(get_current_active_user)):
    return user
