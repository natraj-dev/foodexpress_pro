
from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.models.notification import Notification, NotificationType


def notify(
    db: Session,
    user_id: int,
    type_: NotificationType,
    title: str,
    body: str,
    related_order_id: Optional[int] = None,
) -> Notification:
    notification = Notification(
        user_id=user_id,
        type=type_,
        title=title,
        body=body,
        related_order_id=related_order_id,
    )
    db.add(notification)
    db.flush()
    return notification


ORDER_STATUS_NOTIFICATIONS = {
    "PLACED": (NotificationType.ORDER_CONFIRMED, "Order confirmed", "Your order {order_number} has been placed successfully."),
    "ACCEPTED": (NotificationType.ORDER_ACCEPTED, "Order accepted", "The restaurant has accepted your order {order_number}."),
    "REJECTED": (NotificationType.ORDER_REJECTED, "Order rejected", "Unfortunately your order {order_number} was rejected by the restaurant."),
    "COOKING": (NotificationType.FOOD_PREPARATION, "Preparation started", "Your order {order_number} is now being prepared."),
    "READY_FOR_PICKUP": (NotificationType.FOOD_PREPARATION, "Ready for pickup", "Your order {order_number} is ready and awaiting pickup."),
    "OUT_FOR_DELIVERY": (NotificationType.OUT_FOR_DELIVERY, "Out for delivery", "Your order {order_number} is on its way!"),
    "DELIVERED": (NotificationType.DELIVERED, "Delivered", "Your order {order_number} has been delivered. Enjoy your meal!"),
    "CANCELLED": (NotificationType.ORDER_CANCELLED, "Order cancelled", "Your order {order_number} has been cancelled."),
}


def notify_order_status(db: Session, user_id: int, order_id: int, order_number: str, status_value: str) -> None:
    mapping = ORDER_STATUS_NOTIFICATIONS.get(status_value)
    if not mapping:
        return
    type_, title, body_template = mapping
    notify(db, user_id, type_, title, body_template.format(
        order_number=order_number), related_order_id=order_id)
