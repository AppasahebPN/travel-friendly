"""TripWise AI — Deterministic Mock LLM Provider (dev/test/fallback)."""

from __future__ import annotations

from typing import Optional

from app.integrations.ai.base import (
    AIPlanActivity,
    AIPlanDay,
    AIPlanResponse,
    AIQuestionResponse,
    BaseLLMProvider,
)


class MockDeterministicLLMProvider(BaseLLMProvider):
    """High-quality deterministic generator used in dev/tests or as safe fallback."""

    provider_name = "TripWise Deterministic AI Planner (v1.1)"

    async def generate_plan(
        self,
        preferences: dict,
        destination_data: dict,
        budget_summary: dict,
        weather_summary: dict,
    ) -> AIPlanResponse:
        dest_name = destination_data.get("name", "Selected Destination")
        dest_type = str(destination_data.get("destination_type", "nature")).lower()
        duration = max(1, int(preferences.get("duration_days", 3)))
        budget = float(preferences.get("budget_amount", 15000))
        travelers = max(1, int(preferences.get("traveler_count", 1)))
        basis = str(preferences.get("budget_basis", "per_person"))
        total_cost = budget_summary.get("total_cost_paise", 0) / 100
        per_person_cost = budget_summary.get("per_person_cost_paise", 0) / 100
        is_over = bool(budget_summary.get("is_over_budget", False))

        reasons = [
            (
                f"Evaluated against budget limit of ₹{budget:,.0f} ({basis.replace('_', ' ')}) "
                f"with deterministic estimate of ₹{per_person_cost:,.0f}/person."
            ),
            (
                f"Current weather / climate context for {dest_name}: "
                f"{weather_summary.get('condition_description', 'Check local forecast')}."
            ),
            f"Clusters nearby sights across {duration} day(s) to minimize inter-site transit time.",
        ]

        cost_saving = [
            "Opt for overnight sleeper trains or state buses to save one night's accommodation.",
            "Compare hostel dorm beds and verified family homestays for the lowest shared per-person rate.",
            "Split a local scooter rental when traveling as a pair instead of booking separate autos.",
            "Eat at popular regional thali spots and local dhabas for hygienic budget meals.",
        ]

        itinerary_improvements = [
            "Start outdoor viewpoints and waterfalls before 09:00 to avoid peak midday crowds.",
            "Group attractions on the same geographic corridor on the same day to cut cab backtracking.",
            "Keep a 2-hour flexible buffer on your final day for return station/airport transfers.",
        ]

        attractions = destination_data.get("attractions", [])
        alt_attractions = [
            f"Consider off-beat spot: {a.get('name')}"
            for a in attractions
            if a.get("is_hidden_gem")
        ] or [f"Ask locally for sunrise viewpoints or village markets around {dest_name}."]

        packing = [
            "Valid government photo ID (Aadhaar/DL/Passport) & printed/offline permit copies if required",
            "Refillable water bottle, power bank, and small cash notes for rural stalls",
            "Comfortable walking shoes and a light first-aid pouch",
        ]
        if dest_type in ("mountain", "hill_station", "trekking"):
            packing.append("Layered warm clothing, windcheater, and grip trekking footwear")
        if dest_type in ("beach", "island"):
            packing.append("Reef-safe sunscreen, quick-dry towel, sunglasses, and flip-flops")
        if "monsoon" in str(weather_summary.get("condition_description", "")).lower() or int(
            weather_summary.get("precipitation_probability_pct", 0) or 0
        ) >= 50:
            packing.append("Compact raincoat/poncho and waterproof dry bag for electronics")

        budget_narrative = (
            f"At ₹{per_person_cost:,.0f} per person (₹{total_cost:,.0f} total for {travelers} traveler(s)), "
            f"your estimated journey is {'within' if not is_over else 'over'} your stated budget of "
            f"₹{budget:,.0f}. All figures come strictly from the deterministic integer-paise budget engine."
        )

        days_output = []
        for d in range(1, duration + 1):
            attr1 = attractions[(d * 2 - 2) % len(attractions)] if attractions else {"name": "Local Landmark"}
            attr2 = attractions[(d * 2 - 1) % len(attractions)] if len(attractions) > 1 else {"name": "Scenic Viewpoint"}
            days_output.append(
                AIPlanDay(
                    day_number=d,
                    title=f"Day {d}: Exploring {attr1.get('name', 'Highlights')}",
                    highlights=f"Focus on {attr1.get('category', 'sightseeing')} and nearby local experiences.",
                    activities=[
                        AIPlanActivity(
                            time_slot="09:30 - 12:30",
                            activity_name=attr1.get("name", "Morning Sight"),
                            description=attr1.get("description", "Local cultural and scenic exploration."),
                            cost_explanation=(
                                f"Entry est.: ₹{sum(f.get('amount_paise', 0) for f in attr1.get('fees', [])) / 100:.0f}/person."
                            ),
                            travel_tip="Arrive early for lighter crowds and softer daylight.",
                        ),
                        AIPlanActivity(
                            time_slot="14:30 - 17:30",
                            activity_name=attr2.get("name", "Afternoon Excursion"),
                            description=attr2.get("description", "Relaxed afternoon landmark visit."),
                            cost_explanation=(
                                f"Entry est.: ₹{sum(f.get('amount_paise', 0) for f in attr2.get('fees', [])) / 100:.0f}/person."
                            ),
                            travel_tip="Carry water and verify closing timings locally.",
                        ),
                    ],
                    estimated_day_cost_inr=round(total_cost / duration, 2),
                )
            )

        return AIPlanResponse(
            destination_name=dest_name,
            executive_summary=(
                f"TripWise AI prepared a {duration}-day budget-conscious guide for {dest_name}. "
                f"Every monetary total is computed deterministically; text guidance uses the offline planner."
            ),
            why_recommended=reasons,
            budget_analysis=budget_narrative,
            cost_saving_tips=cost_saving,
            itinerary_improvements=itinerary_improvements,
            alternative_attractions=alt_attractions,
            packing_suggestions=packing,
            days=days_output,
            warnings_and_cautions=[
                "Verify local transit timings on Sundays and public holidays.",
                "Carry physical cash for forest gates, village homestays, and remote tea stalls.",
            ],
            provisional_notes=[
                "Entry fees, fuel rates, and transport fares are sample estimates — verify on official portals.",
            ],
            sources_and_freshness=(
                f"TripWise Database | Weather: {weather_summary.get('source', 'Seasonal model')}"
            ),
            provider_used=self.provider_name,
            fallback_used=False,
        )

    async def answer_question(
        self,
        question: str,
        destination_data: dict,
        budget_summary: dict,
        itinerary_summary: Optional[dict] = None,
    ) -> AIQuestionResponse:
        dest_name = destination_data.get("name", "this destination")
        q_lower = question.lower()
        pp_inr = budget_summary.get("per_person_cost_paise", 0) / 100
        total_inr = budget_summary.get("total_cost_paise", 0) / 100

        if any(k in q_lower for k in ("pack", "cloth", "carry", "bring")):
            answer = (
                f"For {dest_name}, pack comfortable walking shoes, a refillable water bottle, "
                "government ID (plus permit copies if required), a power bank, and small cash notes. "
                "Add warm layers for hills or rain gear if precipitation risk is elevated."
            )
            points = ["ID & permit copies", "Weather-appropriate layers", "Offline map & small cash"]
        elif any(k in q_lower for k in ("budget", "cost", "save", "cheap", "expensive", "price")):
            answer = (
                f"According to TripWise AI's deterministic budget engine, {dest_name} currently estimates "
                f"₹{pp_inr:,.0f} per person (₹{total_inr:,.0f} total). To trim spend, switch to sleeper trains/buses, "
                "share rooms or stay in hostel dorms, and eat at local thali eateries."
            )
            points = [
                f"Current deterministic estimate: ₹{pp_inr:,.0f}/person",
                "Use overnight transit to skip 1 hotel night",
                "Verify live fares on IRCTC/RedBus before booking",
            ]
        elif any(k in q_lower for k in ("permit", "safety", "safe", "crowd", "best time")):
            risks = destination_data.get("seasonal_risks") or {}
            best = (destination_data.get("best_months") or {}).get("months", [])
            has_permit = any(a.get("permit_required") for a in destination_data.get("attractions", []))
            answer = (
                f"{dest_name} is best visited in months {best or 'October–March'}. "
                f"{'Some attractions require permits — check official state tourism portals before arrival. ' if has_permit else ''}"
                f"Seasonal note: {next(iter(risks.values()), 'Check local weather and road advisories.')}"
            )
            points = [
                f"Recommended months: {best or [10, 11, 12, 1, 2, 3]}",
                "Permit required: Yes" if has_permit else "Permit required: Typically no for standard spots",
            ]
        else:
            days_count = len((itinerary_summary or {}).get("days", []))
            answer = (
                f"For {dest_name}"
                f"{f' ({days_count}-day itinerary)' if days_count else ''}, "
                "start early to beat crowds, cluster nearby stops on the same day, and keep local transit buffers. "
                f"Current deterministic estimate is ₹{pp_inr:,.0f}/person."
            )
            points = [
                f"Destination: {dest_name}, {destination_data.get('state', 'India')}",
                "Confirm opening hours & live fares on official portals",
            ]

        return AIQuestionResponse(
            question=question,
            answer=answer,
            key_points=points,
            provider_used=self.provider_name,
            fallback_used=False,
        )
