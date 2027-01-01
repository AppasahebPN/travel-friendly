"""TripWise AI — Destination & Trip Planning Service (demo-mode implementation).

Provides the core business logic bridging API endpoints with the recommendation
engine, budget engine, and seed data.
"""

from __future__ import annotations

import math
from datetime import date, datetime, timezone
from typing import List, Optional, Dict

from app.schemas.schemas import (
    TripPreferencesRequest,
    TripPreviewResponse,
    DestinationRecommendation,
    DestinationBrief,
    DestinationDetail,
    AttractionOut,
    AttractionFeeOut,
    AccommodationOut,
    SeasonalConditionOut,
    RecommendationScore,
    BudgetBreakdown,
    CostLineItem,
    TransportOptionOut,
)
from app.recommendation.engine import (
    CandidateDestination,
    recommend_destinations,
)
from app.budgeting.engine import (
    CostItem,
    estimate_trip_costs,
    calculate_budget,
    build_transport_cost,
    build_accommodation_cost,
    build_food_cost,
    build_entry_fee,
    build_contingency,
    build_local_transport,
    compute_per_person_cost,
)
from app.services.seed_data import (
    DEMO_DESTINATIONS,
    DEMO_TRANSPORT_KEYS,
    DEFAULT_FOOD_PER_DAY_PAISE,
    DEFAULT_LOCAL_TRANSPORT_PAISE,
)


def _get_transport_data(dest_data: dict, origin_city: str) -> dict:
    """Look up transport prices from origin to destination."""
    key = DEMO_TRANSPORT_KEYS.get(origin_city.lower().strip())
    if key and key in dest_data:
        return dest_data[key]
    # Fallback: try first available transport key
    for k_suffix in DEMO_TRANSPORT_KEYS.values():
        if k_suffix in dest_data:
            return dest_data[k_suffix]
    return {}


def _pick_transport_price(transport_data: dict, preferences: List[str]) -> tuple:
    """Pick cheapest matching transport option. Returns (price_paise, type, duration)."""
    best_price = None
    best_type = "unknown"
    best_duration = 0

    for pref in preferences:
        price = transport_data.get(pref)
        dur = transport_data.get(f"duration_{pref}", 0)
        if price is not None:
            if best_price is None or price < best_price:
                best_price = price
                best_type = pref
                best_duration = dur

    # If no preference matched, pick cheapest available
    if best_price is None:
        for key, val in transport_data.items():
            if not key.startswith("duration_") and isinstance(val, int):
                dur = transport_data.get(f"duration_{key}", 0)
                if best_price is None or val < best_price:
                    best_price = val
                    best_type = key
                    best_duration = dur

    return (best_price or 0, best_type, best_duration)


def _pick_accommodation_price(dest_data: dict, pref: str) -> int:
    """Pick accommodation price based on preference."""
    accoms = dest_data.get("accommodations", [])
    if not accoms:
        return 80000  # ₹800 default

    if pref == "budget":
        return min(a.get("indicative_price_paise", 80000) for a in accoms)
    elif pref == "mid_range":
        prices = [a.get("indicative_price_paise", 80000) for a in accoms]
        return max(prices)  # pick higher end
    else:
        return accoms[0].get("indicative_price_paise", 80000)


def _sum_entry_fees(dest_data: dict) -> int:
    """Sum all attraction entry fees."""
    total = 0
    for attr in dest_data.get("attractions", []):
        for fee in attr.get("fees", []):
            if fee.get("fee_type") == "entry":
                total += fee.get("amount_paise", 0)
    return total


def _get_month(prefs: TripPreferencesRequest) -> int:
    """Determine travel month from preferences."""
    if prefs.start_date:
        return prefs.start_date.month
    return datetime.now(timezone.utc).month


def _get_seasonal(dest_data: dict, month: int) -> dict:
    """Get seasonal condition for a specific month."""
    for sc in dest_data.get("seasonal_conditions", []):
        if sc.get("month") == month:
            return sc
    return {}


def _build_candidate(dest_data: dict, origin_city: str, transport_prefs: List[str]) -> CandidateDestination:
    """Build a CandidateDestination from seed data."""
    transport = _get_transport_data(dest_data, origin_city)
    price, ttype, duration = _pick_transport_price(transport, transport_prefs)
    accom_price = _pick_accommodation_price(dest_data, "budget")

    tags = dest_data.get("tags", [])

    return CandidateDestination(
        id=0,  # Will be set during DB integration
        name=dest_data["name"],
        slug=dest_data["slug"],
        state=dest_data["state"],
        region=dest_data.get("region"),
        destination_type=dest_data["destination_type"],
        tags=tags,
        latitude=dest_data["latitude"],
        longitude=dest_data["longitude"],
        best_months=dest_data.get("best_months", {}).get("months", []),
        average_recommended_days=dest_data.get("average_recommended_days", 3),
        is_hidden_gem=dest_data.get("is_hidden_gem", False),
        seasonal_risks=dest_data.get("seasonal_risks"),
        image_url=dest_data.get("image_url"),
        estimated_transport_paise=price,
        estimated_accommodation_paise=accom_price,
        estimated_daily_cost_paise=DEFAULT_FOOD_PER_DAY_PAISE + DEFAULT_LOCAL_TRANSPORT_PAISE,
        travel_duration_minutes=duration,
    )


# ── Public API ───────────────────────────────────────────────────────

def get_all_destinations_demo() -> List[DestinationBrief]:
    """Return all demo destinations as brief summaries."""
    results = []
    for i, d in enumerate(DEMO_DESTINATIONS, start=1):
        results.append(DestinationBrief(
            id=i,
            name=d["name"],
            slug=d["slug"],
            state=d["state"],
            region=d.get("region"),
            description=d["description"],
            latitude=d["latitude"],
            longitude=d["longitude"],
            destination_type=d["destination_type"],
            best_months=d.get("best_months"),
            average_recommended_days=d.get("average_recommended_days", 3),
            tags=d.get("tags"),
            image_url=d.get("image_url"),
            is_hidden_gem=d.get("is_hidden_gem", False),
        ))
    return results


def get_destination_detail_demo(dest_id: int) -> Optional[DestinationDetail]:
    """Return detailed destination data from demo seed."""
    if dest_id < 1 or dest_id > len(DEMO_DESTINATIONS):
        return None

    d = DEMO_DESTINATIONS[dest_id - 1]

    attractions = []
    for j, a in enumerate(d.get("attractions", []), start=1):
        fees = [
            AttractionFeeOut(
                id=k,
                fee_type=f.get("fee_type", "entry"),
                amount_paise=f.get("amount_paise", 0),
                currency="INR",
                applicable_group=f.get("applicable_group", "indian_adult"),
                verification_status="estimated",
                source_url=None,
            )
            for k, f in enumerate(a.get("fees", []), start=1)
        ]
        attractions.append(AttractionOut(
            id=j,
            name=a["name"],
            description=a.get("description", ""),
            category=a.get("category", "other"),
            latitude=a["latitude"],
            longitude=a["longitude"],
            typical_visit_duration_minutes=a.get("typical_visit_duration_minutes", 60),
            opening_hours=a.get("opening_hours"),
            permit_required=a.get("permit_required", False),
            is_hidden_gem=a.get("is_hidden_gem", False),
            fees=fees,
        ))

    accommodations = [
        AccommodationOut(
            id=k,
            name=ac["name"],
            accommodation_type=ac["accommodation_type"],
            indicative_price_paise=ac.get("indicative_price_paise"),
            occupancy_basis=ac.get("occupancy_basis", "per_room_per_night"),
            max_guests=ac.get("max_guests", 2),
            rating=ac.get("rating"),
            review_count=ac.get("review_count"),
            amenities=ac.get("amenities"),
            verification_status=ac.get("verification_status", "estimated"),
            source_url=ac.get("source_url"),
        )
        for k, ac in enumerate(d.get("accommodations", []), start=1)
    ]

    seasonal = [
        SeasonalConditionOut(
            month=sc["month"],
            weather_summary=sc.get("weather_summary", ""),
            crowd_level=sc.get("crowd_level", "unknown"),
            crowd_evidence=sc.get("crowd_evidence", "unknown"),
            accessibility_status=sc.get("accessibility_status", "accessible"),
            risk_notes=sc.get("risk_notes"),
            source_url=sc.get("source_url"),
        )
        for sc in d.get("seasonal_conditions", [])
    ]

    return DestinationDetail(
        id=dest_id,
        name=d["name"],
        slug=d["slug"],
        state=d["state"],
        region=d.get("region"),
        description=d["description"],
        latitude=d["latitude"],
        longitude=d["longitude"],
        destination_type=d["destination_type"],
        best_months=d.get("best_months"),
        average_recommended_days=d.get("average_recommended_days", 3),
        seasonal_risks=d.get("seasonal_risks"),
        tags=d.get("tags"),
        image_url=d.get("image_url"),
        is_hidden_gem=d.get("is_hidden_gem", False),
        source_url=d.get("source_url"),
        last_verified_at=None,
        attractions=attractions,
        accommodations=accommodations,
        seasonal_conditions=seasonal,
    )


def get_trip_preview_demo(prefs: TripPreferencesRequest) -> TripPreviewResponse:
    """Generate destination recommendations in demo mode."""
    travel_month = _get_month(prefs)

    # Normalize budget to per-person paise
    budget_paise = round(prefs.budget_amount * 100)
    if prefs.budget_basis == "total_group":
        budget_per_person_paise = math.ceil(budget_paise / max(prefs.traveler_count, 1))
    else:
        budget_per_person_paise = budget_paise

    # Build candidates
    candidates = []
    for d in DEMO_DESTINATIONS:
        c = _build_candidate(d, prefs.origin_city, prefs.transport_preferences)
        # Get seasonal data
        seasonal = _get_seasonal(d, travel_month)
        c.crowd_level = seasonal.get("crowd_level", "unknown")
        c.crowd_evidence = seasonal.get("crowd_evidence", "unknown")
        c.weather_summary = seasonal.get("weather_summary", "")
        c.accessibility_status = seasonal.get("accessibility_status", "accessible")
        c.risk_notes = seasonal.get("risk_notes")
        candidates.append(c)

    # Run recommendation engine
    scored = recommend_destinations(
        candidates=candidates,
        budget_per_person_paise=budget_per_person_paise,
        user_interests=prefs.interests,
        travel_month=travel_month,
        duration_days=prefs.duration_days,
        traveler_count=prefs.traveler_count,
        crowd_preference=prefs.crowd_preference,
        max_results=5,
    )

    # Convert to response
    recommendations = []
    for sc in scored:
        c = sc.candidate
        seasonal = _get_seasonal(
            DEMO_DESTINATIONS[[d["slug"] for d in DEMO_DESTINATIONS].index(c.slug)],
            travel_month,
        )

        suitability = "good"
        if travel_month in c.best_months:
            suitability = "ideal"
        elif sc.seasonal_score < 0.3:
            suitability = "not_recommended"
        elif sc.seasonal_score < 0.6:
            suitability = "fair"

        travel_dur = c.travel_duration_minutes
        if travel_dur > 0:
            h = travel_dur // 60
            m = travel_dur % 60
            travel_display = f"{h}h {m}m" if h else f"{m}m"
        else:
            travel_display = "Unknown"

        recommendations.append(DestinationRecommendation(
            destination=DestinationBrief(
                id=DEMO_DESTINATIONS.index(
                    next(d for d in DEMO_DESTINATIONS if d["slug"] == c.slug)
                ) + 1,
                name=c.name,
                slug=c.slug,
                state=c.state,
                region=c.region,
                description="",
                latitude=c.latitude,
                longitude=c.longitude,
                destination_type=c.destination_type,
                best_months={"months": c.best_months},
                average_recommended_days=c.average_recommended_days,
                tags=c.tags,
                image_url=c.image_url,
                is_hidden_gem=c.is_hidden_gem,
            ),
            estimated_cost_per_person_paise=c.estimated_total_per_person_paise,
            estimated_travel_cost_paise=c.estimated_transport_paise,
            suggested_days=c.average_recommended_days,
            seasonal_suitability=suitability,
            crowd_level=c.crowd_level,
            crowd_evidence=c.crowd_evidence,
            travel_time_display=travel_display,
            match_reason=sc.match_reason,
            warnings=sc.warnings,
            scores=RecommendationScore(
                budget_score=round(sc.budget_score, 3),
                interest_score=round(sc.interest_score, 3),
                seasonal_score=round(sc.seasonal_score, 3),
                convenience_score=round(sc.convenience_score, 3),
                crowd_score=round(sc.crowd_score, 3),
                total_score=round(sc.total_score, 3),
            ),
        ))

    return TripPreviewResponse(
        preferences=prefs,
        recommendations=recommendations,
        total_candidates=len(DEMO_DESTINATIONS),
        demo_mode=True,
    )


def get_budget_breakdown_demo(
    dest_id: int,
    prefs: TripPreferencesRequest,
) -> Optional[BudgetBreakdown]:
    """Calculate detailed budget breakdown for a destination."""
    if dest_id < 1 or dest_id > len(DEMO_DESTINATIONS):
        return None

    d = DEMO_DESTINATIONS[dest_id - 1]
    transport_data = _get_transport_data(d, prefs.origin_city)
    price, ttype, duration = _pick_transport_price(transport_data, prefs.transport_preferences)
    accom_price = _pick_accommodation_price(d, prefs.accommodation_preference)
    total_entry = _sum_entry_fees(d)
    nights = max(prefs.duration_days - 1, 1)

    # Build cost items
    dest_data = {
        "outbound_transport_paise": price,
        "return_transport_paise": price,
        "accommodation_per_night_paise": accom_price,
        "food_per_day_paise": DEFAULT_FOOD_PER_DAY_PAISE,
        "local_transport_per_day_paise": DEFAULT_LOCAL_TRANSPORT_PAISE,
        "total_entry_fees_paise": total_entry,
        "transport_source": "Demo estimate",
        "accommodation_source": "Demo estimate",
        "fees_source": "Demo estimate",
    }

    cost_items = estimate_trip_costs(
        destination_data=dest_data,
        traveler_count=prefs.traveler_count,
        duration_days=prefs.duration_days,
        transport_type=ttype,
        accommodation_pref=prefs.accommodation_preference,
    )

    budget_paise = round(prefs.budget_amount * 100)

    result = calculate_budget(
        line_items=cost_items,
        budget_amount_paise=budget_paise,
        budget_basis=prefs.budget_basis,
        traveler_count=prefs.traveler_count,
    )

    # Convert to schema
    line_items_out = [
        CostLineItem(
            category=item.category,
            label=item.label,
            amount_paise=item.amount_paise * item.quantity,
            cost_basis=item.cost_basis,
            quantity=item.quantity,
            is_estimated=item.is_estimated,
            is_shared=item.is_shared,
            source=item.source,
            notes=item.notes,
        )
        for item in result.line_items
    ]

    return BudgetBreakdown(
        line_items=line_items_out,
        total_cost_paise=result.total_cost_paise,
        per_person_cost_paise=result.per_person_cost_paise,
        budget_limit_paise=result.budget_limit_paise,
        remaining_paise=result.remaining_paise,
        is_over_budget=result.is_over_budget,
        traveler_count=result.traveler_count,
        missing_costs=[str(mc) for mc in result.missing_costs],
        warnings=result.warnings,
        demo_mode=True,
    )


def get_transport_options_demo(
    origin_city: str,
    dest_id: int,
) -> List[TransportOptionOut]:
    """Get transport comparison for a destination."""
    if dest_id < 1 or dest_id > len(DEMO_DESTINATIONS):
        return []

    d = DEMO_DESTINATIONS[dest_id - 1]
    transport_data = _get_transport_data(d, origin_city)

    options = []
    idx = 1
    for key, val in transport_data.items():
        if key.startswith("duration_"):
            continue
        if not isinstance(val, int):
            continue
        duration = transport_data.get(f"duration_{key}", None)
        options.append(TransportOptionOut(
            id=idx,
            origin_name=origin_city,
            destination_name=d["name"],
            transport_type=key,
            provider=None,
            estimated_price_paise=val,
            price_basis="per_person",
            estimated_duration_minutes=duration,
            source_url=None,
            verification_status="estimated",
        ))
        idx += 1

    options.sort(key=lambda o: o.estimated_price_paise or 999999999)
    return options


# ── Demo Saved Trip Storage ──────────────────────────────────────────

_DEMO_SAVED_TRIPS: Dict[int, dict] = {}
_NEXT_TRIP_ID = 1


def save_trip_demo(req: TripSaveRequest) -> dict:
    global _NEXT_TRIP_ID
    trip_id = _NEXT_TRIP_ID
    _NEXT_TRIP_ID += 1

    d = None
    if 1 <= req.destination_id <= len(DEMO_DESTINATIONS):
        d = DEMO_DESTINATIONS[req.destination_id - 1]

    dest_name = d["name"] if d else "Selected Destination"

    trip = {
        "id": trip_id,
        "title": req.title,
        "origin_name": req.origin_name,
        "destination_id": req.destination_id,
        "destination_name": dest_name,
        "duration_days": req.duration_days,
        "traveler_count": req.traveler_count,
        "budget_amount_paise": req.budget_amount_paise,
        "budget_basis": req.budget_basis,
        "pace": req.pace,
        "status": req.status,
        "itinerary_data": req.itinerary_data or {},
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _DEMO_SAVED_TRIPS[trip_id] = trip
    return trip


def get_trip_demo(trip_id: int) -> Optional[dict]:
    return _DEMO_SAVED_TRIPS.get(trip_id)


def list_saved_trips_demo() -> List[dict]:
    return list(_DEMO_SAVED_TRIPS.values())


def update_trip_demo(trip_id: int, req: TripUpdateRequest) -> Optional[dict]:
    trip = _DEMO_SAVED_TRIPS.get(trip_id)
    if not trip:
        return None
    if req.title is not None:
        trip["title"] = req.title
    if req.pace is not None:
        trip["pace"] = req.pace
    if req.traveler_count is not None:
        trip["traveler_count"] = req.traveler_count
    if req.budget_amount_paise is not None:
        trip["budget_amount_paise"] = req.budget_amount_paise
    return trip


# ── Itinerary Generation & Management ────────────────────────────────

from app.itinerary.engine import (
    generate_itinerary as engine_generate_itinerary,
    GeneratedItinerary,
    replace_itinerary_activity,
    remove_itinerary_activity,
)
from app.integrations.weather import get_destination_weather
from app.integrations.ai_planner import AIPlannerService
from app.integrations.booking import build_transport_booking_link, build_accommodation_booking_link


def generate_itinerary_demo(
    dest_id: int,
    duration_days: int,
    traveler_count: int = 1,
    pace: str = "moderate",
    start_date: Optional[date] = None,
    interests: Optional[List[str]] = None,
) -> Optional[dict]:
    if dest_id < 1 or dest_id > len(DEMO_DESTINATIONS):
        return None
    d = DEMO_DESTINATIONS[dest_id - 1]
    
    # Run the itinerary engine
    itinerary = engine_generate_itinerary(
        destination=d,
        duration_days=duration_days,
        traveler_count=traveler_count,
        pace=pace,
        start_date=start_date,
        interests=interests,
    )

    # Convert to serializable dict matching GeneratedItineraryOut
    days_data = []
    for day in itinerary.days:
        acts = [
            {
                "id": a.id,
                "name": a.name,
                "description": a.description,
                "category": a.category,
                "latitude": a.latitude,
                "longitude": a.longitude,
                "time_slot": a.time_slot,
                "start_time": a.start_time,
                "end_time": a.end_time,
                "visit_duration_minutes": a.visit_duration_minutes,
                "travel_time_to_next_minutes": a.travel_time_to_next_minutes,
                "distance_to_next_km": a.distance_to_next_km,
                "entry_fee_paise": a.entry_fee_paise,
                "local_transport_cost_paise": a.local_transport_cost_paise,
                "permit_required": a.permit_required,
                "is_hidden_gem": a.is_hidden_gem,
                "booking_url": a.booking_url,
                "notes": a.notes,
            }
            for a in day.activities
        ]
        meals = [
            {
                "meal_type": m.meal_type,
                "time_slot": m.time_slot,
                "suggestion": m.suggestion,
                "estimated_cost_paise": m.estimated_cost_paise,
            }
            for m in day.meal_breaks
        ]
        days_data.append({
            "day_number": day.day_number,
            "date_str": day.date_str,
            "title": day.title,
            "theme": day.theme,
            "activities": acts,
            "meal_breaks": meals,
            "daily_spend_paise": day.daily_spend_paise,
            "daily_travel_time_minutes": day.daily_travel_time_minutes,
            "daily_distance_km": day.daily_distance_km,
            "warnings": day.warnings,
            "is_provisional": day.is_provisional,
        })

    return {
        "destination_id": dest_id,
        "destination_name": d["name"],
        "duration_days": duration_days,
        "traveler_count": traveler_count,
        "pace": pace,
        "days": days_data,
        "total_spend_paise": itinerary.total_spend_paise,
        "total_entry_fees_paise": itinerary.total_entry_fees_paise,
        "total_local_transport_paise": itinerary.total_local_transport_paise,
        "warnings": itinerary.warnings,
    }


def get_destination_attractions_demo(dest_id: int) -> List[AttractionOut]:
    detail = get_destination_detail_demo(dest_id)
    return detail.attractions if detail else []


def get_destination_accommodations_demo(dest_id: int) -> List[AccommodationOut]:
    detail = get_destination_detail_demo(dest_id)
    return detail.accommodations if detail else []


async def get_destination_weather_demo(dest_id: int) -> Optional[dict]:
    if dest_id < 1 or dest_id > len(DEMO_DESTINATIONS):
        return None
    d = DEMO_DESTINATIONS[dest_id - 1]
    return await get_destination_weather(
        latitude=d.get("latitude"),
        longitude=d.get("longitude"),
        destination_name=d["name"],
    )


async def get_ai_plan_demo(dest_id: int, preferences: dict) -> Optional[dict]:
    if dest_id < 1 or dest_id > len(DEMO_DESTINATIONS):
        return None
    d = DEMO_DESTINATIONS[dest_id - 1]
    
    # Budget preview
    from app.schemas.schemas import TripPreferencesRequest
    prefs_req = TripPreferencesRequest(
        origin_city=preferences.get("origin_city", "New Delhi"),
        duration_days=preferences.get("duration_days", 3),
        budget_amount=preferences.get("budget_amount", 15000),
        budget_basis=preferences.get("budget_basis", "per_person"),
        traveler_count=preferences.get("traveler_count", 1),
    )
    budget = get_budget_breakdown_demo(dest_id, prefs_req)
    weather = await get_destination_weather(d.get("latitude"), d.get("longitude"), d["name"])
    
    ai_service = AIPlannerService()
    plan = await ai_service.create_plan(
        preferences=preferences,
        destination_data=d,
        budget_summary={
            "total_cost_paise": budget.total_cost_paise if budget else 0,
            "per_person_cost_paise": budget.per_person_cost_paise if budget else 0,
            "is_over_budget": budget.is_over_budget if budget else False,
        },
        weather_summary=weather,
    )
    return plan.model_dump()

