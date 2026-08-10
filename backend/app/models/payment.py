
from __future__ import annotations

import enum
from typing import List, Optional

from sqlalchemy import Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin


class PaymentMethod(str, enum.Enum):
    CARD = "CARD"
    UPI = "UPI"
    NET_BANKING = "NET_BANKING"
    COD = "COD"
    WALLET = "WALLET"


class PaymentStatus(str, enum.Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"


class Payment(Base, TimestampMixin):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id"), unique=True, nullable=False)
    method: Mapped[PaymentMethod] = mapped_column(
        Enum(PaymentMethod), nullable=False)
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus), default=PaymentStatus.PENDING, index=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    transaction_ref: Mapped[Optional[str]] = mapped_column(
        String(64), unique=True, nullable=True)
    gateway_response: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)

    order: Mapped["Order"] = relationship(back_populates="payment")


class Wallet(Base, TimestampMixin):
    __tablename__ = "wallets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), unique=True, nullable=False)
    balance: Mapped[float] = mapped_column(Float, default=0.0)

    user: Mapped["User"] = relationship(back_populates="wallet")
    transactions: Mapped[List["WalletTransaction"]] = relationship(
        back_populates="wallet", cascade="all, delete-orphan")


class WalletTransactionType(str, enum.Enum):
    RECHARGE = "RECHARGE"
    CASHBACK = "CASHBACK"
    REWARD_POINTS_REDEEM = "REWARD_POINTS_REDEEM"
    REFERRAL_BONUS = "REFERRAL_BONUS"
    ORDER_PAYMENT = "ORDER_PAYMENT"
    REFUND_CREDIT = "REFUND_CREDIT"


class WalletTransaction(Base, TimestampMixin):
    __tablename__ = "wallet_transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    wallet_id: Mapped[int] = mapped_column(
        ForeignKey("wallets.id"), nullable=False)
    type: Mapped[WalletTransactionType] = mapped_column(
        Enum(WalletTransactionType), nullable=False)
    # positive = credit, negative = debit
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    balance_after: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True)

    wallet: Mapped["Wallet"] = relationship(back_populates="transactions")
