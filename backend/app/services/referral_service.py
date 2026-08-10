
from __future__ import annotations

import secrets
import string

from sqlalchemy.orm import Session

from app.models.notification import NotificationType
from app.models.order import Order
from app.models.payment import Wallet, WalletTransaction, WalletTransactionType
from app.models.referral import Referral, ReferralStatus
from app.models.user import Customer, User
from app.services.notification_service import notify

REFERRAL_REWARD_AMOUNT = 50.0


def generate_referral_code(db: Session) -> str:
    while True:
        code = "".join(secrets.choice(string.ascii_uppercase +
                       string.digits) for _ in range(8))
        if not db.query(Customer).filter(Customer.referral_code == code).first():
            return code


def _credit_wallet(db: Session, user_id: int, amount: float, description: str) -> None:
    wallet = db.query(Wallet).filter(Wallet.user_id == user_id).first()
    if not wallet:
        wallet = Wallet(user_id=user_id, balance=0.0)
        db.add(wallet)
        db.flush()
    wallet.balance = round(wallet.balance + amount, 2)
    db.add(
        WalletTransaction(
            wallet_id=wallet.id,
            type=WalletTransactionType.REFERRAL_BONUS,
            amount=amount,
            balance_after=wallet.balance,
            description=description,
        )
    )


def maybe_reward_referral_on_first_order(db: Session, order: Order) -> None:
    """
    MODULE 43: Referral Coupons -- called after an order is placed. If this is the
    customer's first-ever order and they signed up via a referral, both the
    referrer and the referred customer are credited.
    """
    order_count = db.query(Order).filter(
        Order.customer_id == order.customer_id).count()
    if order_count != 1:
        return  # not their first order

    referral = (
        db.query(Referral)
        .join(User, User.id == Referral.referred_user_id)
        .join(Customer, Customer.user_id == User.id)
        .filter(Customer.id == order.customer_id, Referral.status == ReferralStatus.PENDING)
        .first()
    )
    if not referral:
        return

    referral.status = ReferralStatus.REWARDED
    referral.reward_amount = REFERRAL_REWARD_AMOUNT

    _credit_wallet(db, referral.referrer_user_id, REFERRAL_REWARD_AMOUNT,
                   "Referral bonus -- your friend placed their first order")
    _credit_wallet(db, referral.referred_user_id, REFERRAL_REWARD_AMOUNT,
                   "Welcome bonus for joining via a referral")

    notify(
        db, referral.referrer_user_id, NotificationType.WALLET_UPDATE,
        "Referral bonus earned!", f"You earned Rs.{REFERRAL_REWARD_AMOUNT:.2f} because your friend placed their first order.",
    )
