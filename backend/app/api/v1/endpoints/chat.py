
from __future__ import annotations

from typing import List, Optional

import asyncio

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.models.chat import ChatThreadType, Message
from app.models.order import Order
from app.models.user import User
from app.db.session import get_db
from app.schemas.chat import MessageCreate, MessageOut
from app.services.ollama_service import get_chatbot_reply

router = APIRouter(prefix="/chat", tags=["In-App Chat"])


@router.post("/messages", response_model=MessageOut, status_code=201)
def send_message(payload: MessageCreate, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    if payload.order_id:
        order = db.get(Order, payload.order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found.")

    message = Message(
        thread_type=payload.thread_type,
        order_id=payload.order_id,
        sender_id=user.id,
        receiver_id=payload.receiver_id,
        content=payload.content,
        image_url=payload.image_url,
    )
    db.add(message)
    db.commit()
    db.refresh(message)

    # MODULE 19 integration: auto-reply on the support thread using the local Ollama model.
    if payload.thread_type == ChatThreadType.CUSTOMER_SUPPORT and payload.content:
        context = f"User role: {user.role.value}. No order context attached." if not payload.order_id else f"Regarding order #{payload.order_id}."
        reply_text = asyncio.run(get_chatbot_reply(payload.content, context))
        if not reply_text:
            reply_text = "Thanks for reaching out! I'm having trouble reaching our AI assistant right now -- a human support agent will follow up with you shortly."
        db.add(
            Message(
                thread_type=ChatThreadType.CUSTOMER_SUPPORT,
                order_id=payload.order_id,
                sender_id=user.id,
                receiver_id=None,
                content=reply_text,
                is_ai_generated=True,
            )
        )
        db.commit()

    return message


@router.get("/messages", response_model=List[MessageOut])
def get_messages(
    thread_type: ChatThreadType,
    order_id: Optional[int] = None,
    counterpart_id: Optional[int] = Query(
        None, description="The other user's id, for direct threads"),
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    query = db.query(Message).filter(Message.thread_type == thread_type)
    if order_id:
        query = query.filter(Message.order_id == order_id)

    if thread_type == ChatThreadType.CUSTOMER_SUPPORT:
        query = query.filter(Message.sender_id ==
                             user.id) if counterpart_id is None else query
    elif counterpart_id:
        query = query.filter(
            or_(
                and_(Message.sender_id == user.id,
                     Message.receiver_id == counterpart_id),
                and_(Message.sender_id == counterpart_id,
                     Message.receiver_id == user.id),
            )
        )
    return query.order_by(Message.created_at.asc()).all()


@router.patch("/messages/{message_id}/read", response_model=MessageOut)
def mark_message_read(message_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    message = db.get(Message, message_id)
    if not message:
        raise HTTPException(status_code=404, detail="Message not found.")
    message.is_read = True
    db.commit()
    db.refresh(message)
    return message
