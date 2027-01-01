"""TripWise AI — Shared AI Planner schemas and BaseLLMProvider interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional

from pydantic import BaseModel, Field


class AIPlanActivity(BaseModel):
    time_slot: str
    activity_name: str
    description: str
    cost_explanation: str
    travel_tip: Optional[str] = None


class AIPlanDay(BaseModel):
    day_number: int
    title: str
    highlights: str
    activities: List[AIPlanActivity]
    estimated_day_cost_inr: float


class AIPlanResponse(BaseModel):
    destination_name: str
    executive_summary: str
    why_recommended: List[str]
    budget_analysis: str
    cost_saving_tips: List[str]
    itinerary_improvements: List[str] = Field(default_factory=list)
    alternative_attractions: List[str] = Field(default_factory=list)
    packing_suggestions: List[str] = Field(default_factory=list)
    days: List[AIPlanDay]
    warnings_and_cautions: List[str]
    provisional_notes: List[str]
    sources_and_freshness: str
    provider_used: str
    fallback_used: bool = False


class AIQuestionResponse(BaseModel):
    question: str
    answer: str
    key_points: List[str] = Field(default_factory=list)
    budget_disclaimer: str = (
        "All monetary totals are calculated strictly by TripWise AI's deterministic "
        "integer-paise budget engine, not by the language model."
    )
    provider_used: str
    fallback_used: bool = False


def build_plan_prompt(
    preferences: dict,
    destination_data: dict,
    budget_summary: dict,
    weather_summary: dict,
) -> str:
    """Build a structured JSON-only prompt anchoring the LLM to deterministic numbers."""
    dest_name = destination_data.get("name", "Selected Destination")
    duration = preferences.get("duration_days", 3)
    travelers = preferences.get("traveler_count", 1)
    budget_inr = preferences.get("budget_amount", 15000)
    basis = preferences.get("budget_basis", "per_person")
    total_inr = budget_summary.get("total_cost_paise", 0) / 100
    pp_inr = budget_summary.get("per_person_cost_paise", 0) / 100
    attractions = [a.get("name") for a in destination_data.get("attractions", [])][:8]

    return (
        f"You are TripWise AI, an expert budget travel advisor for India.\n"
        f"Destination: {dest_name} ({destination_data.get('state', '')})\n"
        f"Trip: {duration} days, {travelers} traveler(s), stated budget ₹{budget_inr:,.0f} ({basis}).\n"
        f"DETERMINISTIC BUDGET ENGINE TOTALS (DO NOT INVENT OR CONTRADICT): "
        f"total=₹{total_inr:,.0f}, per_person=₹{pp_inr:,.0f}, "
        f"over_budget={budget_summary.get('is_over_budget', False)}.\n"
        f"Weather: {weather_summary.get('condition_description', 'Unknown')}, "
        f"temp={weather_summary.get('temperature_celsius', 'N/A')}C.\n"
        f"Attractions: {', '.join(str(x) for x in attractions)}.\n"
        f"Respond ONLY with valid JSON matching keys: "
        f"destination_name, executive_summary, why_recommended (list), budget_analysis, "
        f"cost_saving_tips (list), itinerary_improvements (list), alternative_attractions (list), "
        f"packing_suggestions (list), days (list of {{day_number, title, highlights, "
        f"activities: [{{time_slot, activity_name, description, cost_explanation, travel_tip}}], "
        f"estimated_day_cost_inr}}), warnings_and_cautions (list), provisional_notes (list), "
        f"sources_and_freshness."
    )


def build_qa_prompt(
    question: str,
    destination_data: dict,
    budget_summary: dict,
    itinerary_summary: Optional[dict] = None,
) -> str:
    total_inr = budget_summary.get("total_cost_paise", 0) / 100
    pp_inr = budget_summary.get("per_person_cost_paise", 0) / 100
    return (
        f"You are TripWise AI answering a traveler question about {destination_data.get('name', 'India')}.\n"
        f"Question: {question}\n"
        f"Deterministic Budget: total=₹{total_inr:,.0f}, per_person=₹{pp_inr:,.0f}.\n"
        f"Itinerary days: {len((itinerary_summary or {}).get('days', []))}.\n"
        f"Do NOT invent live ticket prices or claim bookings are confirmed.\n"
        f"Respond ONLY with valid JSON: {{\"question\": \"...\", \"answer\": \"...\", \"key_points\": [\"...\"]}}"
    )


class BaseLLMProvider(ABC):
    provider_name: str = "base"

    @abstractmethod
    async def generate_plan(
        self,
        preferences: dict,
        destination_data: dict,
        budget_summary: dict,
        weather_summary: dict,
    ) -> AIPlanResponse:
        """Generate structured travel plan and explanation."""

    @abstractmethod
    async def answer_question(
        self,
        question: str,
        destination_data: dict,
        budget_summary: dict,
        itinerary_summary: Optional[dict] = None,
    ) -> AIQuestionResponse:
        """Answer a natural-language question about the current trip."""
