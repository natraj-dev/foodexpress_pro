
from __future__ import annotations

import json
import logging
from typing import Optional

import httpx

from app.core.config import settings

logger = logging.getLogger("foodexpress.ollama")


class OllamaUnavailableError(Exception):
    """Raised when the local Ollama server cannot be reached or errors out."""


async def _chat(messages: list[dict], temperature: float = 0.4, timeout: float = 30.0) -> str:
    """
    Calls Ollama's /api/chat endpoint (non-streaming) and returns the assistant's
    text content. Raises OllamaUnavailableError on any connection/HTTP failure so
    callers can gracefully fall back to rule-based logic instead of crashing the
    request when Ollama isn't running.
    """
    url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/chat"
    payload = {
        "model": settings.OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "options": {"temperature": temperature},
    }
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data.get("message", {}).get("content", "").strip()
    except (httpx.HTTPError, json.JSONDecodeError, KeyError) as exc:
        logger.warning("Ollama call failed: %s", exc)
        raise OllamaUnavailableError(str(exc)) from exc


async def get_food_recommendation_narrative(
    customer_name: str,
    dietary_preference: Optional[str],
    preferred_cuisines: Optional[str],
    order_history_summary: str,
    candidate_items: list[dict],
) -> Optional[str]:
    """
    MODULE 18 - AI Food Recommendation Engine.
    Asks the local model to pick and justify a short personalized shortlist from
    candidate_items (already pre-filtered by SQL for availability/cuisine match).
    Returns a short natural-language blurb, or None if Ollama is unreachable
    (caller falls back to a deterministic ranking in that case).
    """
    items_text = "\n".join(
        f"- id={i['id']} | {i['name']} | {i['food_type']} | Rs.{i['price']} | restaurant: {i['restaurant_name']}"
        for i in candidate_items[:20]
    )
    system = (
        "You are the recommendation copywriter for a food delivery app called FoodExpress Pro. "
        "Given a customer's preferences and a short candidate menu list, write ONE short, warm, "
        "specific sentence (max 30 words) recommending 2-3 items by name and briefly saying why. "
        "Do not invent items that are not in the candidate list. No markdown, no preamble."
    )
    user = (
        f"Customer: {customer_name}\n"
        f"Dietary preference: {dietary_preference or 'no preference stated'}\n"
        f"Preferred cuisines: {preferred_cuisines or 'no preference stated'}\n"
        f"Recent order pattern: {order_history_summary or 'no order history yet'}\n\n"
        f"Candidate items:\n{items_text}\n\n"
        "Write the one-sentence recommendation now."
    )
    try:
        return await _chat(
            [{"role": "system", "content": system},
                {"role": "user", "content": user}],
            temperature=0.6,
        )
    except OllamaUnavailableError:
        return None


async def get_chatbot_reply(
    user_message: str,
    context_summary: str,
) -> Optional[str]:
    """
    MODULE 19 - AI Customer Support Chatbot.
    context_summary carries relevant, already-authorized data (the user's own
    recent order/refund/delivery status) fetched server-side, so the model
    answers from real account data rather than hallucinating it.
    """
    system = (
        "You are FoodExpress Pro's customer support assistant. Be concise, friendly, and precise. "
        "Only use the ACCOUNT CONTEXT provided below to answer questions about orders, refunds, or "
        "deliveries -- never invent order numbers, statuses, or amounts. If the account context does "
        "not contain the answer, say you'll connect them with a human agent for that specific detail. "
        "Keep replies under 80 words."
    )
    user = f"ACCOUNT CONTEXT:\n{context_summary}\n\nCUSTOMER MESSAGE:\n{user_message}"
    try:
        return await _chat(
            [{"role": "system", "content": system},
                {"role": "user", "content": user}],
            temperature=0.3,
        )
    except OllamaUnavailableError:
        return None


async def get_smart_search_summary(query: str, results_summary: str) -> Optional[str]:
    """MODULE 18 - Smart Search: a one-line natural language gloss over structured search results."""
    system = (
        "You summarize food-delivery search results in ONE short sentence (max 25 words), "
        "friendly and specific, based only on the results provided. No markdown."
    )
    user = f"Search query: {query}\nResults found: {results_summary}"
    try:
        return await _chat(
            [{"role": "system", "content": system},
                {"role": "user", "content": user}],
            temperature=0.4,
        )
    except OllamaUnavailableError:
        return None


async def get_demand_forecast_narrative(restaurant_name: str, forecast_summary: str) -> Optional[str]:
    """MODULE 38 - AI Demand Prediction: narrates an already-computed statistical forecast."""
    system = (
        "You write one short, concrete sentence (max 35 words) for a restaurant owner "
        "summarizing a demand forecast. No markdown, no preamble, just the sentence."
    )
    user = f"Restaurant: {restaurant_name}. {forecast_summary}"
    try:
        return await _chat(
            [{"role": "system", "content": system},
                {"role": "user", "content": user}],
            temperature=0.5,
        )
    except OllamaUnavailableError:
        return None
