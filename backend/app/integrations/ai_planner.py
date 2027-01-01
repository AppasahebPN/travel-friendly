"""TripWise AI — AI Travel Planner Service (env-configured provider + safe fallback)."""

from __future__ import annotations

import logging
from typing import Optional

from app.core.config import LLMProvider, get_settings
from app.integrations.ai.base import (
    AIPlanActivity,
    AIPlanDay,
    AIPlanResponse,
    AIQuestionResponse,
    BaseLLMProvider,
)
from app.integrations.ai.gemini_provider import GeminiLLMProvider
from app.integrations.ai.mock_provider import MockDeterministicLLMProvider
from app.integrations.ai.openai_provider import OpenAILLMProvider

logger = logging.getLogger(__name__)


def build_llm_provider() -> BaseLLMProvider:
    """Instantiate configured LLM provider based on environment variables."""
    settings = get_settings()
    if settings.llm_provider == LLMProvider.GEMINI and settings.gemini_api_key:
        return GeminiLLMProvider(
            api_key=settings.gemini_api_key,
            model=settings.gemini_model,
            base_url=settings.gemini_base_url,
            timeout_seconds=settings.ai_timeout_seconds,
            max_retries=settings.ai_max_retries,
        )
    if settings.llm_provider == LLMProvider.OPENAI and settings.openai_api_key:
        return OpenAILLMProvider(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            base_url=settings.openai_base_url,
            timeout_seconds=settings.ai_timeout_seconds,
            max_retries=settings.ai_max_retries,
        )
    return MockDeterministicLLMProvider()


class AIPlannerService:
    def __init__(self, provider: Optional[BaseLLMProvider] = None):
        self.provider: BaseLLMProvider = provider or build_llm_provider()
        self.fallback = MockDeterministicLLMProvider()

    async def create_plan(
        self,
        preferences: dict,
        destination_data: dict,
        budget_summary: dict,
        weather_summary: dict,
    ) -> AIPlanResponse:
        """Invoke configured provider with validation and deterministic fallback."""
        try:
            plan = await self.provider.generate_plan(
                preferences, destination_data, budget_summary, weather_summary
            )
            # Re-anchor authoritative budget note so LLM cannot override deterministic math
            total_inr = budget_summary.get("total_cost_paise", 0) / 100
            pp_inr = budget_summary.get("per_person_cost_paise", 0) / 100
            if f"{int(pp_inr)}" not in plan.budget_analysis.replace(",", ""):
                plan.provisional_notes.append(
                    f"Verified deterministic total: ₹{total_inr:,.0f} (₹{pp_inr:,.0f}/person)."
                )
            return plan
        except Exception as exc:
            logger.warning("AI provider '%s' failed (%s); falling back to deterministic planner.", self.provider.provider_name, exc)
            result = await self.fallback.generate_plan(
                preferences, destination_data, budget_summary, weather_summary
            )
            result.fallback_used = True
            return result

    async def answer_question(
        self,
        question: str,
        destination_data: dict,
        budget_summary: dict,
        itinerary_summary: Optional[dict] = None,
    ) -> AIQuestionResponse:
        try:
            return await self.provider.answer_question(
                question, destination_data, budget_summary, itinerary_summary
            )
        except Exception as exc:
            logger.warning("AI Q&A provider '%s' failed (%s); using fallback.", self.provider.provider_name, exc)
            result = await self.fallback.answer_question(
                question, destination_data, budget_summary, itinerary_summary
            )
            result.fallback_used = True
            return result


__all__ = [
    "AIPlanActivity",
    "AIPlanDay",
    "AIPlanResponse",
    "AIQuestionResponse",
    "AIPlannerService",
    "BaseLLMProvider",
    "GeminiLLMProvider",
    "MockDeterministicLLMProvider",
    "OpenAILLMProvider",
    "build_llm_provider",
]
