from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


# ---------- MODULE 18: AI Food Recommendation Engine ----------
class RecommendationOut(BaseModel):
    personalized: List[dict] = []       # [{food_item_id, name, reason}]
    trending: List[dict] = []
    cuisine_suggestions: List[str] = []
    meal_recommendations: List[dict] = []
    ai_note: Optional[str] = None       # short natural-language blurb from the local Ollama model


class SmartSearchRequest(BaseModel):
    query: str


class SmartSearchOut(BaseModel):
    restaurants: List[dict] = []
    food_items: List[dict] = []
    ai_summary: Optional[str] = None


# ---------- MODULE 19: AI Customer Support Chatbot ----------
class ChatbotRequest(BaseModel):
    message: str
    order_id: Optional[int] = None


class ChatbotResponse(BaseModel):
    reply: str
    suggested_actions: List[str] = []
