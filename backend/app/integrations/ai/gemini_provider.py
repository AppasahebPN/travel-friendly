"""TripWise AI — Google Gemini REST Provider (strict JSON + retries + validation)."""

from __future__ import annotations

import json
import re
from typing import Optional

import httpx

from app.integrations.ai.base import (
    AIPlanResponse,
    AIQuestionResponse,
    BaseLLMProvider,
    build_plan_prompt,
    build_qa_prompt,
)


def _extract_json_object(raw_text: str) -> dict:
    """Safely extract and parse JSON object even if wrapped in markdown fences."""
    text = raw_text.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fence:
        text = fence.group(1)
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end > start:
            text = text[start: end + 1]
    return json.loads(text)


class GeminiLLMProvider(BaseLLMProvider):
    """Calls Google Gemini generateContent REST API with strict Pydantic validation."""

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-2.0-flash",
        base_url: str = "https://generativelanguage.googleapis.com/v1beta",
        timeout_seconds: float = 15.0,
        max_retries: int = 2,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.transport = transport
        self.provider_name = f"Google Gemini ({model})"

    async def _invoke(self, prompt: str) -> dict:
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured.")

        url = f"{self.base_url}/models/{self.model}:generateContent"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.3,
                "responseMimeType": "application/json",
            },
        }
        headers = {"x-goog-api-key": self.api_key, "Content-Type": "application/json"}

        last_err: Optional[Exception] = None
        for _ in range(self.max_retries + 1):
            try:
                async with httpx.AsyncClient(
                    timeout=self.timeout_seconds,
                    transport=self.transport,
                ) as client:
                    resp = await client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                body = resp.json()
                text = (
                    body.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                )
                if not text:
                    raise ValueError("Empty content returned by Gemini.")
                return _extract_json_object(text)
            except Exception as exc:
                last_err = exc
        raise RuntimeError(f"Gemini request failed after retries: {last_err}") from last_err

    async def generate_plan(
        self,
        preferences: dict,
        destination_data: dict,
        budget_summary: dict,
        weather_summary: dict,
    ) -> AIPlanResponse:
        prompt = build_plan_prompt(preferences, destination_data, budget_summary, weather_summary)
        data = await self._invoke(prompt)
        data["provider_used"] = self.provider_name
        data["fallback_used"] = False
        return AIPlanResponse.model_validate(data)

    async def answer_question(
        self,
        question: str,
        destination_data: dict,
        budget_summary: dict,
        itinerary_summary: Optional[dict] = None,
    ) -> AIQuestionResponse:
        prompt = build_qa_prompt(question, destination_data, budget_summary, itinerary_summary)
        data = await self._invoke(prompt)
        data.setdefault("question", question)
        data["provider_used"] = self.provider_name
        data["fallback_used"] = False
        return AIQuestionResponse.model_validate(data)
