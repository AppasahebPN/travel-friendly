"""TripWise AI — Database-Backed Trip & Destination Service.

Replaces runtime dependency on in-memory DEMO_DESTINATIONS with real SQLAlchemy
repository queries while preserving the deterministic budgeting, recommendation,
and itinerary optimization engines.
"""

from __future__ import annotations

import math
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.budgeting.engine import (
    calculate_budget,
    compare_actual_vs_estimated,
    compute_group_settlement,
    estimate_trip_costs,
    optimize_budget,
)
from app.core.config import get_settings
from app.integrations.ai_planner import AIPlannerService
from app.integrations.booking import build_accommodation_booking_link, build_transport_booking_link
from app.integrations.maps import build_map_payload
from app.integrations.weather import get_destination_weather
from app.itinerary.engine import (
    GeneratedItinerary,
    ItineraryActivity,
    ItineraryDay,
    ItineraryMealBreak,
    apply_weather_alternatives,
    generate_itinerary as engine_generate_itinerary,
    optimize_day_route,
    regenerate_itinerary_day,
)
from app.models.models import Destination, Trip
from app.recommendation.engine import CandidateDestination, recommend_destinations
from app.repositories.destination_repository import DestinationRepository
from app.repositories.trip_repository import TripRepository
from app.schemas.schemas import (
    AccommodationOut,
    AttractionFeeOut,
    AttractionOut,
    BudgetBreakdown,
    CostLineItem,
    DestinationBrief,
    DestinationDetail,
    DestinationRecommendation,
    RecommendationScore,
    SeasonalConditionOut,
    TransportOptionOut,
    TripPreferencesRequest,
    TripPreviewResponse,
    TripSaveRequest,
    TripUpdateRequest,
)
from app.services.seed_data import DEFAULT_FOOD_PER_DAY_PAISE, DEFAULT_LOCAL_TRANSPORT_PAISE


def _dest_to_brief(d: Destination) -> DestinationBrief:
    return DestinationBrief(
        id=d.id,
        name=d.name,
        slug=d.slug,
        state=d.state,
        region=d.region,
        description=d.description,
        latitude=d.latitude,
        longitude=d.longitude,
        destination_type=d.destination_type,
        difficulty_level=d.difficulty_level,
        average_daily_budget_paise=d.average_daily_budget_paise,
        best_months=d.best_months,
        average_recommended_days=d.average_recommended_days,
        tags=list(d.tags) if isinstance(d.tags, list) else None,
        image_url=d.image_url,
        is_hidden_gem=d.is_hidden_gem,
        last_verified_at=d.last_verified_at,
    )


def _attr_to_dict(a) -> dict:
    return {
        "id": a.id,
        "name": a.name,
        "description": a.description,
        "category": a.category,
        "latitude": a.latitude,
        "longitude": a.longitude,
        "typical_visit_duration_minutes": a.typical_visit_duration_minutes,
        "opening_hours": a.opening_hours,
        "permit_required": a.permit_required,
        "is_hidden_gem": a.is_hidden_gem,
        "fees": [
            {
                "id": f.id,
                "fee_type": f.fee_type,
                "amount_paise": f.amount_paise,
                "applicable_group": f.applicable_group,
                "verification_status": f.verification_status,
                "source_url": f.source_url,
                "notes": f.notes,
            }
            for f in (a.fees or [])
        ],
    }


def _dest_to_dict(d: Destination) -> dict:
    return {
        "id": d.id,
        "name": d.name,
        "slug": d.slug,
        "state": d.state,
        "region": d.region,
        "description": d.description,
        "latitude": d.latitude,
        "longitude": d.longitude,
        "destination_type": d.destination_type,
        "difficulty_level": d.difficulty_level,
        "average_daily_budget_paise": d.average_daily_budget_paise,
        "best_months": d.best_months,
        "average_recommended_days": d.average_recommended_days,
        "seasonal_risks": d.seasonal_risks,
        "tags": list(d.tags) if isinstance(d.tags, list) else [],
        "is_hidden_gem": d.is_hidden_gem,
        "source_url": d.source_url,
        "attractions": [_attr_to_dict(a) for a in (d.attractions or [])],
        "accommodations": [
            {
                "id": acc.id,
                "name": acc.name,
                "accommodation_type": acc.accommodation_type,
                "indicative_price_paise": acc.indicative_price_paise,
                "occupancy_basis": acc.occupancy_basis,
                "max_guests": acc.max_guests,
                "verification_status": acc.verification_status,
                "source_url": acc.source_url or acc.booking_url,
            }
            for acc in (d.accommodations or [])
        ],
    }


def _dest_to_detail(d: Destination) -> DestinationDetail:
    attrs = [
        AttractionOut(
            id=a.id,
            name=a.name,
            description=a.description,
            category=a.category,
            latitude=a.latitude,
            longitude=a.longitude,
            typical_visit_duration_minutes=a.typical_visit_duration_minutes,
            opening_hours=a.opening_hours,
            permit_required=a.permit_required,
            is_hidden_gem=a.is_hidden_gem,
            fees=[
                AttractionFeeOut(
                    id=f.id,
                    fee_type=f.fee_type,
                    amount_paise=f.amount_paise,
                    currency=f.currency,
                    applicable_group=f.applicable_group,
                    verification_status=f.verification_status,
                    source_url=f.source_url,
                )
                for f in (a.fees or [])
            ],
        )
        for a in (d.attractions or [])
    ]
    accoms = [
        AccommodationOut(
            id=acc.id,
            name=acc.name,
            accommodation_type=acc.accommodation_type,
            indicative_price_paise=acc.indicative_price_paise,
            occupancy_basis=acc.occupancy_basis,
            max_guests=acc.max_guests,
            rating=acc.rating,
            review_count=acc.review_count,
            amenities=acc.amenities,
            verification_status=acc.verification_status,
            source_url=acc.booking_url or acc.source_url or build_accommodation_booking_link(d.name, acc.accommodation_type)["booking_url"],
        )
        for acc in (d.accommodations or [])
    ]
    seasonal = [
        SeasonalConditionOut(
            month=s.month,
            weather_summary=s.weather_summary,
            crowd_level=s.crowd_level,
            crowd_evidence=s.crowd_evidence,
            accessibility_status=s.accessibility_status,
            risk_notes=s.risk_notes,
            source_url=s.source_url,
        )
        for s in sorted(d.seasonal_conditions or [], key=lambda x: x.month)
    ]
    return DestinationDetail(
        **_dest_to_brief(d).model_dump(),
        seasonal_risks=d.seasonal_risks,
        source_url=d.source_url,
        attractions=attrs,
        accommodations=accoms,
        seasonal_conditions=seasonal,
    )


def _itinerary_to_dict(itinerary: GeneratedItinerary) -> dict:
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
        "destination_id": itinerary.destination_id,
        "destination_name": itinerary.destination_name,
        "duration_days": itinerary.duration_days,
        "traveler_count": itinerary.traveler_count,
        "pace": itinerary.pace,
        "days": days_data,
        "total_spend_paise": itinerary.total_spend_paise,
        "total_entry_fees_paise": itinerary.total_entry_fees_paise,
        "total_local_transport_paise": itinerary.total_local_transport_paise,
        "warnings": itinerary.warnings,
    }


def _dict_to_itinerary(data: dict) -> GeneratedItinerary:
    days = []
    for d in data.get("days", []):
        acts = [
            ItineraryActivity(
                id=a.get("id", idx + 1),
                name=a.get("name", "Attraction"),
                description=a.get("description", ""),
                category=a.get("category", "sightseeing"),
                latitude=a.get("latitude"),
                longitude=a.get("longitude"),
                time_slot=a.get("time_slot", "morning"),
                start_time=a.get("start_time", "09:30"),
                end_time=a.get("end_time", "11:00"),
                visit_duration_minutes=int(a.get("visit_duration_minutes", 60)),
                travel_time_to_next_minutes=int(a.get("travel_time_to_next_minutes", 0)),
                distance_to_next_km=float(a.get("distance_to_next_km", 0.0)),
                entry_fee_paise=int(a.get("entry_fee_paise", 0)),
                local_transport_cost_paise=int(a.get("local_transport_cost_paise", 0)),
                permit_required=bool(a.get("permit_required", False)),
                is_hidden_gem=bool(a.get("is_hidden_gem", False)),
                booking_url=a.get("booking_url"),
                notes=a.get("notes"),
            )
            for idx, a in enumerate(d.get("activities", []))
        ]
        meals = [
            ItineraryMealBreak(
                meal_type=m.get("meal_type", "lunch"),
                time_slot=m.get("time_slot", "13:00 - 14:00"),
                suggestion=m.get("suggestion", "Local eatery"),
                estimated_cost_paise=int(m.get("estimated_cost_paise", 0)),
            )
            for m in d.get("meal_breaks", [])
        ]
        days.append(
            ItineraryDay(
                day_number=int(d.get("day_number", 1)),
                date_str=d.get("date_str"),
                title=d.get("title", "Day"),
                theme=d.get("theme", "Exploration"),
                activities=acts,
                meal_breaks=meals,
                daily_spend_paise=int(d.get("daily_spend_paise", 0)),
                daily_travel_time_minutes=int(d.get("daily_travel_time_minutes", 0)),
                daily_distance_km=float(d.get("daily_distance_km", 0.0)),
                warnings=list(d.get("warnings", [])),
                is_provisional=bool(d.get("is_provisional", False)),
            )
        )
    return GeneratedItinerary(
        destination_id=int(data.get("destination_id", 0)),
        destination_name=str(data.get("destination_name", "Destination")),
        duration_days=int(data.get("duration_days", len(days) or 1)),
        traveler_count=int(data.get("traveler_count", 1)),
        pace=str(data.get("pace", "moderate")),
        days=days,
        total_spend_paise=int(data.get("total_spend_paise", 0)),
        total_entry_fees_paise=int(data.get("total_entry_fees_paise", 0)),
        total_local_transport_paise=int(data.get("total_local_transport_paise", 0)),
        warnings=list(data.get("warnings", [])),
    )


def _trip_to_dict(t: Trip) -> dict:
    return {
        "id": t.id,
        "user_id": t.user_id,
        "title": t.title,
        "origin_name": t.origin_name,
        "destination_id": t.destination_id,
        "start_date": t.start_date.isoformat() if t.start_date else None,
        "end_date": t.end_date.isoformat() if t.end_date else None,
        "duration_days": t.duration_days,
        "traveler_count": t.traveler_count,
        "budget_amount_paise": t.budget_amount_paise,
        "budget_basis": t.budget_basis,
        "pace": t.pace,
        "status": t.status,
        "total_estimated_cost_paise": t.total_estimated_cost_paise,
        "itinerary_data": t.itinerary_data,
        "itinerary_version": t.itinerary_version,
        "sync_version": t.sync_version,
        "client_trip_id": t.client_trip_id,
        "is_shared": t.is_shared,
        "share_token": t.share_token,
        "created_at": t.created_at.isoformat() if t.created_at else datetime.now(timezone.utc).isoformat(),
        "updated_at": t.updated_at.isoformat() if t.updated_at else datetime.now(timezone.utc).isoformat(),
    }


class TripServiceDB:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.dest_repo = DestinationRepository(db)
        self.trip_repo = TripRepository(db)
        self.settings = get_settings()

    async def list_destinations(self, **filters) -> List[DestinationBrief]:
        rows, _total = await self.dest_repo.list_destinations(**filters)
        return [_dest_to_brief(d) for d in rows]

    async def list_destinations_paginated(self, **filters) -> dict:
        rows, total = await self.dest_repo.list_destinations(**filters)
        return {
            "items": [_dest_to_brief(d).model_dump() for d in rows],
            "total": total,
            "limit": filters.get("limit", 100),
            "offset": filters.get("offset", 0),
        }

    async def get_destination_detail(self, destination_id: int) -> Optional[DestinationDetail]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        return _dest_to_detail(d) if d else None

    async def get_attractions(self, destination_id: int) -> List[AttractionOut]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        return _dest_to_detail(d).attractions if d else []

    async def get_accommodations(self, destination_id: int) -> List[AccommodationOut]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        return _dest_to_detail(d).accommodations if d else []

    async def get_weather(self, destination_id: int) -> Optional[dict]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        if not d:
            return None
        return await get_destination_weather(d.latitude, d.longitude, d.name)

    async def get_map_data(self, destination_id: int) -> Optional[dict]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        if not d:
            return None
        return build_map_payload(_dest_to_dict(d), [_attr_to_dict(a) for a in (d.attractions or [])])

    async def get_nearby(self, latitude: float, longitude: float, radius_km: float = 350.0, limit: int = 10) -> List[dict]:
        pairs = await self.dest_repo.get_nearby_destinations(latitude, longitude, radius_km, limit)
        return [
            {**_dest_to_brief(d).model_dump(), "distance_km": dist}
            for d, dist in pairs
        ]

    async def get_transport_options(self, origin_city: str, destination_id: int) -> List[TransportOptionOut]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        if not d:
            return []
        rows = await self.dest_repo.get_transport_options(origin_city, d.name)
        options: List[TransportOptionOut] = []
        for row in rows:
            link = build_transport_booking_link(row.transport_type, origin_city, d.name)
            options.append(
                TransportOptionOut(
                    id=row.id,
                    origin_name=origin_city,
                    destination_name=d.name,
                    transport_type=row.transport_type,
                    provider=row.provider or link["provider_name"],
                    estimated_price_paise=row.estimated_price_paise,
                    price_basis=row.price_basis,
                    estimated_duration_minutes=row.estimated_duration_minutes,
                    source_url=row.source_url or link["booking_url"],
                    verification_status=row.verification_status,
                )
            )
        return options

    async def _pick_best_transport(
        self, origin_city: str, dest_name: str, preferences: List[str]
    ) -> tuple[int, str, int]:
        opts = await self.dest_repo.get_transport_options(origin_city, dest_name)
        if not opts:
            return (0, "unknown", 0)
        pref_set = {p.lower() for p in preferences}
        matching = [o for o in opts if o.transport_type.lower() in pref_set and o.estimated_price_paise]
        pool = matching if matching else [o for o in opts if o.estimated_price_paise]
        if not pool:
            return (0, opts[0].transport_type, opts[0].estimated_duration_minutes or 0)
        best = min(pool, key=lambda o: o.estimated_price_paise or 10**12)
        return (best.estimated_price_paise or 0, best.transport_type, best.estimated_duration_minutes or 0)

    def _pick_stay_price(self, d: Destination, pref: str) -> int:
        prices = [a.indicative_price_paise for a in (d.accommodations or []) if a.indicative_price_paise]
        if not prices:
            return 80000
        if pref == "budget":
            return min(prices)
        if pref == "mid_range":
            return max(prices)
        return prices[0]

    def _sum_entry_fees(self, d: Destination) -> int:
        total = 0
        for a in d.attractions or []:
            for f in a.fees or []:
                if f.fee_type == "entry":
                    total += int(f.amount_paise or 0)
        return total

    async def preview_trip(self, prefs: TripPreferencesRequest) -> TripPreviewResponse:
        destinations = await self.dest_repo.get_all_with_relations()
        travel_month = prefs.start_date.month if prefs.start_date else date.today().month
        candidates: List[CandidateDestination] = []

        for d in destinations:
            if prefs.destination_preference and prefs.destination_preference != "anywhere":
                pref_l = prefs.destination_preference.lower()
                if pref_l not in (d.state.lower(), d.slug.lower(), d.name.lower()):
                    continue

            t_price, _t_type, t_dur = await self._pick_best_transport(
                prefs.origin_city, d.name, prefs.transport_preferences
            )
            stay_price = self._pick_stay_price(d, prefs.accommodation_preference)
            fees_total = self._sum_entry_fees(d)
            seasonal = next((s for s in (d.seasonal_conditions or []) if s.month == travel_month), None)
            best_months = (d.best_months or {}).get("months", []) if isinstance(d.best_months, dict) else []

            candidates.append(
                CandidateDestination(
                    id=d.id,
                    name=d.name,
                    slug=d.slug,
                    state=d.state,
                    region=d.region,
                    destination_type=d.destination_type,
                    tags=list(d.tags) if isinstance(d.tags, list) else [],
                    latitude=d.latitude,
                    longitude=d.longitude,
                    best_months=best_months,
                    average_recommended_days=d.average_recommended_days,
                    is_hidden_gem=d.is_hidden_gem,
                    seasonal_risks=d.seasonal_risks,
                    image_url=d.image_url,
                    estimated_transport_paise=t_price,
                    estimated_daily_cost_paise=DEFAULT_FOOD_PER_DAY_PAISE + DEFAULT_LOCAL_TRANSPORT_PAISE + (fees_total // max(1, prefs.duration_days)),
                    estimated_accommodation_paise=stay_price,
                    crowd_level=seasonal.crowd_level if seasonal else "unknown",
                    crowd_evidence=seasonal.crowd_evidence if seasonal else "unknown",
                    weather_summary=seasonal.weather_summary if seasonal else "",
                    accessibility_status=seasonal.accessibility_status if seasonal else "accessible",
                    risk_notes=seasonal.risk_notes if seasonal else None,
                    travel_duration_minutes=t_dur,
                )
            )

        budget_paise = round(prefs.budget_amount * 100)
        budget_pp_paise = (
            math.ceil(budget_paise / max(1, prefs.traveler_count))
            if prefs.budget_basis == "total_group"
            else budget_paise
        )
        scored = recommend_destinations(
            candidates=candidates,
            budget_per_person_paise=budget_pp_paise,
            user_interests=prefs.interests,
            travel_month=travel_month,
            duration_days=prefs.duration_days,
            traveler_count=prefs.traveler_count,
            crowd_preference=prefs.crowd_preference,
            max_results=10,
        )

        dest_by_id = {d.id: d for d in destinations}
        recs: List[DestinationRecommendation] = []
        for s in scored:
            if s.is_rejected:
                continue
            d_obj = dest_by_id[s.candidate.id]
            dur_mins = s.candidate.travel_duration_minutes
            dur_display = f"{dur_mins // 60}h {dur_mins % 60}m" if dur_mins else ""
            recs.append(
                DestinationRecommendation(
                    destination=_dest_to_brief(d_obj),
                    estimated_cost_per_person_paise=s.candidate.estimated_total_per_person_paise,
                    estimated_travel_cost_paise=s.candidate.estimated_transport_paise * 2,
                    suggested_days=d_obj.average_recommended_days,
                    seasonal_suitability="optimal" if travel_month in (s.candidate.best_months or []) else "off_season",
                    crowd_level=s.candidate.crowd_level,
                    crowd_evidence=s.candidate.crowd_evidence,
                    travel_time_display=dur_display,
                    match_reason=s.match_reason or "Matches your travel preferences.",
                    warnings=s.warnings,
                    scores=RecommendationScore(
                        budget_score=round(s.budget_score, 1),
                        interest_score=round(s.interest_score, 1),
                        seasonal_score=round(s.seasonal_score, 1),
                        convenience_score=round(s.convenience_score, 1),
                        crowd_score=round(s.crowd_score, 1),
                        total_score=round(s.total_score, 1),
                    ),
                )
            )

        return TripPreviewResponse(
            preferences=prefs,
            recommendations=recs,
            total_candidates=len(candidates),
            demo_mode=self.settings.demo_mode,
        )

    async def calculate_budget_breakdown(
        self,
        destination_id: int,
        prefs: TripPreferencesRequest,
    ) -> Optional[BudgetBreakdown]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        if not d:
            return None
        t_price, t_type, _dur = await self._pick_best_transport(
            prefs.origin_city, d.name, prefs.transport_preferences
        )
        stay_price = self._pick_stay_price(d, prefs.accommodation_preference)
        fees_total = self._sum_entry_fees(d)

        dest_cost_data = {
            "outbound_transport_paise": t_price,
            "return_transport_paise": t_price,
            "transport_source": f"Sample estimate ({prefs.origin_city} → {d.name})",
            "accommodation_per_night_paise": stay_price,
            "accommodation_source": "Indicative stay estimate",
            "food_per_day_paise": DEFAULT_FOOD_PER_DAY_PAISE,
            "local_transport_per_day_paise": DEFAULT_LOCAL_TRANSPORT_PAISE,
            "total_entry_fees_paise": fees_total,
            "fees_source": "Sample attraction entry fees",
        }
        items = estimate_trip_costs(
            destination_data=dest_cost_data,
            traveler_count=prefs.traveler_count,
            duration_days=prefs.duration_days,
            transport_type=t_type,
            accommodation_pref=prefs.accommodation_preference,
        )
        result = calculate_budget(
            line_items=items,
            budget_amount_paise=round(prefs.budget_amount * 100),
            budget_basis=prefs.budget_basis,
            traveler_count=prefs.traveler_count,
        )
        return BudgetBreakdown(
            line_items=[
                CostLineItem(
                    category=i.category,
                    label=i.label,
                    amount_paise=i.amount_paise,
                    cost_basis=i.cost_basis,
                    quantity=i.quantity,
                    is_estimated=i.is_estimated,
                    is_shared=i.is_shared,
                    source=i.source,
                    notes=i.notes,
                )
                for i in result.line_items
            ],
            total_cost_paise=result.total_cost_paise,
            per_person_cost_paise=result.per_person_cost_paise,
            budget_limit_paise=result.budget_limit_paise,
            remaining_paise=result.remaining_paise,
            is_over_budget=result.is_over_budget,
            traveler_count=result.traveler_count,
            missing_costs=result.missing_costs,
            warnings=result.warnings,
            demo_mode=self.settings.demo_mode,
        )

    async def optimize_destination_budget(
        self,
        destination_id: int,
        prefs: TripPreferencesRequest,
        important_labels: Optional[List[str]] = None,
    ) -> Optional[dict]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        if not d:
            return None
        opts = await self.dest_repo.get_transport_options(prefs.origin_city, d.name)
        priced_opts = [o.estimated_price_paise for o in opts if o.estimated_price_paise]
        cheapest_transport = min(priced_opts) if priced_opts else None
        stay_prices = [a.indicative_price_paise for a in (d.accommodations or []) if a.indicative_price_paise]
        cheapest_stay = min(stay_prices) if stay_prices else None

        t_price, t_type, _ = await self._pick_best_transport(
            prefs.origin_city, d.name, prefs.transport_preferences
        )
        stay_price = self._pick_stay_price(d, prefs.accommodation_preference)
        items = estimate_trip_costs(
            destination_data={
                "outbound_transport_paise": t_price,
                "return_transport_paise": t_price,
                "accommodation_per_night_paise": stay_price,
                "food_per_day_paise": DEFAULT_FOOD_PER_DAY_PAISE,
                "local_transport_per_day_paise": DEFAULT_LOCAL_TRANSPORT_PAISE,
                "total_entry_fees_paise": self._sum_entry_fees(d),
            },
            traveler_count=prefs.traveler_count,
            duration_days=prefs.duration_days,
            transport_type=t_type,
        )
        return optimize_budget(
            line_items=items,
            budget_amount_paise=round(prefs.budget_amount * 100),
            budget_basis=prefs.budget_basis,
            traveler_count=prefs.traveler_count,
            alternative_transport_paise=cheapest_transport,
            alternative_stay_paise=cheapest_stay,
            nights=max(1, prefs.duration_days - 1),
            important_labels=important_labels,
        )

    async def generate_itinerary(
        self,
        destination_id: int,
        duration_days: int,
        traveler_count: int,
        pace: str,
        start_date: Optional[date] = None,
        interests: Optional[List[str]] = None,
    ) -> Optional[dict]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        if not d:
            return None
        itinerary = engine_generate_itinerary(
            destination=_dest_to_dict(d),
            duration_days=duration_days,
            traveler_count=traveler_count,
            pace=pace,
            start_date=start_date,
            interests=interests,
        )
        weather = await get_destination_weather(d.latitude, d.longitude, d.name)
        apply_weather_alternatives(itinerary, int(weather.get("precipitation_probability_pct", 0) or 0))
        return _itinerary_to_dict(itinerary)

    async def regenerate_day(
        self,
        destination_id: int,
        current_itinerary: dict,
        day_number: int,
        pace: Optional[str] = None,
        interests: Optional[List[str]] = None,
    ) -> Optional[dict]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        if not d:
            return None
        itin = _dict_to_itinerary(current_itinerary)
        updated = regenerate_itinerary_day(_dest_to_dict(d), itin, day_number, pace=pace, interests=interests)
        return _itinerary_to_dict(updated)

    async def optimize_route(
        self,
        destination_id: int,
        current_itinerary: dict,
        day_number: int,
    ) -> Optional[dict]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        if not d:
            return None
        is_mtn = d.destination_type in ("mountain", "hill_station", "trekking")
        itin = _dict_to_itinerary(current_itinerary)
        updated = optimize_day_route(itin, day_number, is_mountain=is_mtn)
        return _itinerary_to_dict(updated)

    async def get_ai_plan(self, destination_id: int, preferences: dict) -> Optional[dict]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        if not d:
            return None
        prefs_req = TripPreferencesRequest(
            origin_city=preferences.get("origin_city", "New Delhi"),
            duration_days=int(preferences.get("duration_days", 3)),
            budget_amount=float(preferences.get("budget_amount", 15000)),
            budget_basis=preferences.get("budget_basis", "per_person"),
            traveler_count=int(preferences.get("traveler_count", 1)),
        )
        budget = await self.calculate_budget_breakdown(destination_id, prefs_req)
        weather = await get_destination_weather(d.latitude, d.longitude, d.name)
        ai_service = AIPlannerService()
        plan = await ai_service.create_plan(
            preferences=preferences,
            destination_data=_dest_to_dict(d),
            budget_summary={
                "total_cost_paise": budget.total_cost_paise if budget else 0,
                "per_person_cost_paise": budget.per_person_cost_paise if budget else 0,
                "is_over_budget": budget.is_over_budget if budget else False,
            },
            weather_summary=weather,
        )
        return plan.model_dump()

    async def answer_ai_question(
        self,
        destination_id: int,
        question: str,
        origin_city: str,
        duration_days: int,
        budget_amount: float,
        budget_basis: str,
        traveler_count: int,
        itinerary_summary: Optional[dict] = None,
    ) -> Optional[dict]:
        d = await self.dest_repo.get_destination_by_id(destination_id)
        if not d:
            return None
        prefs_req = TripPreferencesRequest(
            origin_city=origin_city,
            duration_days=duration_days,
            budget_amount=budget_amount,
            budget_basis=budget_basis,
            traveler_count=traveler_count,
        )
        budget = await self.calculate_budget_breakdown(destination_id, prefs_req)
        ai_service = AIPlannerService()
        resp = await ai_service.answer_question(
            question=question,
            destination_data=_dest_to_dict(d),
            budget_summary={
                "total_cost_paise": budget.total_cost_paise if budget else 0,
                "per_person_cost_paise": budget.per_person_cost_paise if budget else 0,
                "is_over_budget": budget.is_over_budget if budget else False,
            },
            itinerary_summary=itinerary_summary,
        )
        return resp.model_dump()

    # ── Saved Trips ──────────────────────────────────────────────────

    async def save_trip(
        self,
        req: TripSaveRequest,
        user_id: Optional[int] = None,
    ) -> dict:
        total_est = None
        if isinstance(req.itinerary_data, dict):
            total_est = req.itinerary_data.get("total_spend_paise")
        trip = await self.trip_repo.create_trip(
            title=req.title,
            origin_name=req.origin_name,
            destination_id=req.destination_id,
            duration_days=req.duration_days,
            traveler_count=req.traveler_count,
            budget_amount_paise=req.budget_amount_paise,
            budget_basis=req.budget_basis,
            pace=req.pace,
            status=req.status,
            itinerary_data=req.itinerary_data,
            total_estimated_cost_paise=total_est,
            user_id=user_id,
            guest_token=req.guest_token,
            client_trip_id=req.client_trip_id,
        )
        return _trip_to_dict(trip)

    async def get_expense_summary(self, trip: Trip) -> dict:
        expenses = await self.trip_repo.list_expenses(trip.id)
        raw = [
            {
                "amount_paise": e.amount_paise,
                "category": e.category,
                "paid_by": e.paid_by,
                "split_among_count": e.split_among_count,
                "is_shared": e.is_shared,
            }
            for e in expenses
        ]
        estimated = trip.total_estimated_cost_paise or trip.budget_amount_paise
        return {
            "comparison": compare_actual_vs_estimated(estimated, raw, trip.traveler_count),
            "settlement": compute_group_settlement(raw),
            "expenses": [
                {
                    "id": e.id,
                    "trip_id": e.trip_id,
                    "category": e.category,
                    "title": e.title,
                    "amount_paise": e.amount_paise,
                    "paid_by": e.paid_by,
                    "split_among_count": e.split_among_count,
                    "is_shared": e.is_shared,
                    "notes": e.notes,
                    "incurred_at": e.incurred_at.isoformat() if e.incurred_at else None,
                }
                for e in expenses
            ],
        }
