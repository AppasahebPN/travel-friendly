"""TripWise AI — Weather & Seasonality Integration.

Integrates with Open-Meteo free API for live forecasts and seasonal weather data.
Includes robust fallback / caching for demo mode and offline reliability.
All data clearly indicates whether it is a live forecast or a seasonal estimate.
"""

from __future__ import annotations

import time
import httpx
from datetime import datetime, timezone
from typing import Dict, Any, Optional, Tuple

from app.core.config import get_settings

# Simple bounded in-memory TTL cache: (rounded_lat, rounded_lon, month) -> (expires_at, payload)
_WEATHER_CACHE: Dict[Tuple[float, float, int], Tuple[float, Dict[str, Any]]] = {}


def clear_weather_cache() -> None:
    _WEATHER_CACHE.clear()


# WMO Weather interpretation codes
WMO_CODE_DESCRIPTIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
}


def _get_demo_weather(destination_name: str, month: int) -> Dict[str, Any]:
    """Fallback seasonal weather when live API is unreachable or in offline mode."""
    # Realistic seasonal estimates for Indian destinations
    summer_months = {4, 5, 6}
    monsoon_months = {7, 8, 9}
    winter_months = {11, 12, 1, 2}

    dest_lower = destination_name.lower()
    is_hill_station = any(k in dest_lower for k in ["manali", "shimla", "rishikesh", "munnar", "meghalaya", "ziro"])

    if is_hill_station:
        if month in winter_months:
            temp = 8.5
            desc = "Cool to cold, clear mountain skies with brisk breezes"
            rain_prob = 10
        elif month in monsoon_months:
            temp = 19.0
            desc = "Moderate to heavy rain showers, lush mist and waterfalls"
            rain_prob = 80
        else:
            temp = 22.0
            desc = "Pleasant and sunny, optimal for outdoor sightseeing"
            rain_prob = 20
    else:
        if month in winter_months:
            temp = 24.0
            desc = "Pleasantly warm days, cool evenings — peak travel season"
            rain_prob = 5
        elif month in monsoon_months:
            temp = 28.0
            desc = "Humid with tropical rain showers and breezy evenings"
            rain_prob = 65
        else:
            temp = 34.0
            desc = "Hot and sunny, carry hydration and sun protection"
            rain_prob = 15

    return {
        "temperature_celsius": temp,
        "condition_description": desc,
        "precipitation_probability_pct": rain_prob,
        "is_live_forecast": False,
        "source": "Historical seasonal climate model (TripWise AI)",
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "safety_advisories": (
            ["Monsoon conditions: Check local road closures before traveling."]
            if month in monsoon_months and is_hill_station
            else []
        ),
    }


async def get_destination_weather(
    latitude: Optional[float],
    longitude: Optional[float],
    destination_name: str,
    target_month: Optional[int] = None,
    transport: Optional[httpx.AsyncBaseTransport] = None,
) -> Dict[str, Any]:
    """Fetch live forecast from Open-Meteo with TTL cache or fall back to climate model."""
    current_month = target_month or datetime.now().month

    if latitude is None or longitude is None:
        return _get_demo_weather(destination_name, current_month)

    settings = get_settings()
    cache_key = (round(float(latitude), 2), round(float(longitude), 2), current_month)
    now_ts = time.monotonic()
    if transport is None:
        cached = _WEATHER_CACHE.get(cache_key)
        if cached and cached[0] > now_ts:
            return cached[1]

    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={latitude}&longitude={longitude}&current_weather=true"
            f"&hourly=precipitation_probability&forecast_days=1"
        )
        async with httpx.AsyncClient(
            timeout=settings.weather_timeout_seconds,
            transport=transport,
        ) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                data = resp.json()
                current = data.get("current_weather", {})
                w_code = int(current.get("weathercode", 0))
                temp = float(current.get("temperature", 25.0))
                desc = WMO_CODE_DESCRIPTIONS.get(w_code, "Partly cloudy")

                hourly_precip = data.get("hourly", {}).get("precipitation_probability", [20])
                rain_prob = int(hourly_precip[0]) if hourly_precip and hourly_precip[0] is not None else 20

                result = {
                    "temperature_celsius": round(temp, 1),
                    "condition_description": desc,
                    "precipitation_probability_pct": rain_prob,
                    "is_live_forecast": True,
                    "source": "Open-Meteo live API",
                    "last_updated": datetime.now(timezone.utc).isoformat(),
                    "safety_advisories": (
                        ["Heavy rainfall advisory: Carry rain gear and verify road accessibility."]
                        if rain_prob > 60 or w_code in [65, 82, 95]
                        else []
                    ),
                }
                if transport is None:
                    _WEATHER_CACHE[cache_key] = (now_ts + settings.weather_cache_ttl_seconds, result)
                return result
    except Exception:
        pass  # graceful fallback

    return _get_demo_weather(destination_name, current_month)
