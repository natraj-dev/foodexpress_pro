
from __future__ import annotations

import math


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0  # Earth radius in km
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * \
        math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)


def estimate_minutes(distance_km: float, avg_speed_kmph: float = 22.0, prep_buffer_minutes: int = 12) -> int:
    """Rough ETA: prep buffer (kitchen time) + travel time at an average urban delivery speed."""
    travel_minutes = (distance_km / max(avg_speed_kmph, 1)) * 60
    return max(10, int(round(prep_buffer_minutes + travel_minutes)))
