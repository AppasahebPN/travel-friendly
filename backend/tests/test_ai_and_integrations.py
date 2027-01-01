"""TripWise AI — AI Providers, Weather Cache/Fallback, and OSM Map Tests."""

import json
import httpx

from app.integrations.ai.gemini_provider import GeminiLLMProvider
from app.integrations.ai.openai_provider import OpenAILLMProvider
from app.integrations.ai_planner import AIPlannerService
from app.integrations.maps import build_map_payload, build_osm_navigation_url
from app.integrations.weather import clear_weather_cache, get_destination_weather


_SAMPLE_PLAN_JSON = {
    "destination_name": "Hampi",
    "executive_summary": "Budget heritage weekend.",
    "why_recommended": ["Fits budget", "Rich UNESCO ruins"],
    "budget_analysis": "Per-person estimate matches deterministic calculation of ₹8,000.",
    "cost_saving_tips": ["Take overnight train from Bengaluru"],
    "itinerary_improvements": ["Start early at Virupaksha"],
    "alternative_attractions": ["Sanapur Lake"],
    "packing_suggestions": ["Sun hat", "Water bottle"],
    "days": [
        {
            "day_number": 1,
            "title": "Sacred Center",
            "highlights": "Temples and bazaar",
            "activities": [
                {
                    "time_slot": "09:30 - 11:30",
                    "activity_name": "Virupaksha Temple",
                    "description": "Ancient temple.",
                    "cost_explanation": "Free entry",
                    "travel_tip": "Visit early",
                }
            ],
            "estimated_day_cost_inr": 1500.0,
        }
    ],
    "warnings_and_cautions": ["Carry water"],
    "provisional_notes": ["Verify fees locally"],
    "sources_and_freshness": "TripWise DB",
}


async def test_gemini_provider_valid_response():
    def handler(request: httpx.Request) -> httpx.Response:
        assert "generateContent" in str(request.url)
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {"content": {"parts": [{"text": json.dumps(_SAMPLE_PLAN_JSON)}]}}
                ]
            },
        )

    provider = GeminiLLMProvider(api_key="test-key", transport=httpx.MockTransport(handler))
    service = AIPlannerService(provider=provider)
    plan = await service.create_plan(
        preferences={"duration_days": 1, "budget_amount": 10000, "traveler_count": 1},
        destination_data={"name": "Hampi", "state": "Karnataka", "attractions": []},
        budget_summary={"total_cost_paise": 800000, "per_person_cost_paise": 800000, "is_over_budget": False},
        weather_summary={"condition_description": "Sunny", "temperature_celsius": 28},
    )
    assert plan.destination_name == "Hampi"
    assert plan.fallback_used is False
    assert "Google Gemini" in plan.provider_used


async def test_openai_provider_malformed_json_falls_back_gracefully():
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "NOT VALID JSON AT ALL {"}}]},
        )

    provider = OpenAILLMProvider(
        api_key="test-key",
        max_retries=0,
        transport=httpx.MockTransport(handler),
    )
    service = AIPlannerService(provider=provider)
    plan = await service.create_plan(
        preferences={"duration_days": 2, "budget_amount": 10000, "traveler_count": 2},
        destination_data={"name": "Gokarna", "state": "Karnataka", "attractions": []},
        budget_summary={"total_cost_paise": 1200000, "per_person_cost_paise": 600000, "is_over_budget": False},
        weather_summary={"condition_description": "Clear", "temperature_celsius": 30},
    )
    assert plan.fallback_used is True
    assert "Deterministic" in plan.provider_used
    assert len(plan.days) == 2


async def test_weather_live_and_failure_fallback():
    clear_weather_cache()

    def ok_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "current_weather": {"temperature": 21.5, "weathercode": 2},
                "hourly": {"precipitation_probability": [15]},
            },
        )

    live = await get_destination_weather(25.46, 91.36, "Meghalaya", transport=httpx.MockTransport(ok_handler))
    assert live["is_live_forecast"] is True
    assert live["temperature_celsius"] == 21.5

    def fail_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(503)

    fallback = await get_destination_weather(25.46, 91.36, "Meghalaya", transport=httpx.MockTransport(fail_handler))
    assert fallback["is_live_forecast"] is False
    assert "climate model" in fallback["source"].lower()


def test_osm_map_payload():
    payload = build_map_payload(
        {"id": 1, "name": "Hampi", "latitude": 15.335, "longitude": 76.460},
        [{"id": 10, "name": "Virupaksha Temple", "category": "temple", "latitude": 15.3351, "longitude": 76.4599}],
    )
    assert payload["attribution"] == "© OpenStreetMap contributors"
    assert len(payload["markers"]) == 2
    assert "openstreetmap.org" in build_osm_navigation_url(15.3, 76.4, 15.4, 76.5)


async def test_ai_ask_endpoint(client):
    resp = await client.post("/v1/trips/1/ai-ask", json={
        "question": "What should I pack and how can I cut budget?",
        "origin_city": "New Delhi",
        "duration_days": 3,
        "budget_amount": 15000,
        "budget_basis": "per_person",
        "traveler_count": 2,
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["answer"]
    assert "deterministic" in data["budget_disclaimer"].lower()
