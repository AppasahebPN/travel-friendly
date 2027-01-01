"""TripWise AI — Idempotent Database Seeder (used by CLI, dev startup, and tests)."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import List, Dict, Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import (
    Accommodation,
    Attraction,
    AttractionFee,
    Destination,
    PublishStatus,
    SeasonalCondition,
    TransportOption,
)
from app.services.seed_data import DEMO_DESTINATIONS
from app.services.seed_data_extended import EXTENDED_DESTINATIONS

logger = logging.getLogger(__name__)

_HUB_MAP = {
    "transport_from_delhi": "New Delhi",
    "transport_from_bangalore": "Bengaluru",
    "transport_from_kolkata": "Kolkata",
}


def get_all_seed_destinations() -> List[Dict[str, Any]]:
    """Combine base 8 + extended 44 destinations (52 total), deduplicated by slug."""
    seen = set()
    combined: List[Dict[str, Any]] = []
    for d in list(DEMO_DESTINATIONS) + list(EXTENDED_DESTINATIONS):
        slug = d["slug"]
        if slug not in seen:
            seen.add(slug)
            combined.append(d)
    return combined


async def seed_database_session(
    session: AsyncSession,
    destinations: List[Dict[str, Any]] | None = None,
) -> int:
    """Seed destinations, attractions, fees, stays, seasonal data, and transport options.

    Returns the number of newly inserted destinations. Safe to run repeatedly.
    """
    items = destinations if destinations is not None else get_all_seed_destinations()
    now = datetime.now(timezone.utc)
    inserted = 0

    for d_data in items:
        existing = (
            await session.execute(select(Destination).where(Destination.slug == d_data["slug"]))
        ).scalar_one_or_none()
        if existing is not None:
            continue

        # Estimate daily budget from accommodations if not explicitly set
        accoms = d_data.get("accommodations", [])
        default_budget = 200000
        if accoms:
            min_stay = min((a.get("indicative_price_paise") or 80000) for a in accoms)
            default_budget = max(120000, min_stay + 80000)

        dest = Destination(
            name=d_data["name"],
            slug=d_data["slug"],
            state=d_data["state"],
            region=d_data.get("region"),
            country_code="IN",
            description=d_data.get("description", ""),
            latitude=float(d_data["latitude"]),
            longitude=float(d_data["longitude"]),
            destination_type=d_data["destination_type"],
            difficulty_level=d_data.get("difficulty_level", "easy"),
            average_daily_budget_paise=int(d_data.get("average_daily_budget_paise", default_budget)),
            best_months=d_data.get("best_months"),
            average_recommended_days=int(d_data.get("average_recommended_days", 3)),
            seasonal_risks=d_data.get("seasonal_risks"),
            tags=d_data.get("tags"),
            image_url=d_data.get("image_url"),
            is_hidden_gem=bool(d_data.get("is_hidden_gem", False)),
            published_status=PublishStatus.PUBLISHED.value,
            source_url=d_data.get("source_url"),
            last_verified_at=now,
        )
        session.add(dest)
        await session.flush()

        for a_data in d_data.get("attractions", []):
            attr = Attraction(
                destination_id=dest.id,
                name=a_data["name"],
                description=a_data.get("description", ""),
                category=a_data.get("category", "other"),
                latitude=float(a_data.get("latitude", dest.latitude)),
                longitude=float(a_data.get("longitude", dest.longitude)),
                typical_visit_duration_minutes=int(a_data.get("typical_visit_duration_minutes", 90)),
                opening_hours=a_data.get("opening_hours"),
                permit_required=bool(a_data.get("permit_required", False)),
                is_hidden_gem=bool(a_data.get("is_hidden_gem", False)),
                published_status=PublishStatus.PUBLISHED.value,
                last_verified_at=now,
            )
            session.add(attr)
            await session.flush()

            for f_data in a_data.get("fees", []):
                session.add(
                    AttractionFee(
                        attraction_id=attr.id,
                        fee_type=f_data.get("fee_type", "entry"),
                        amount_paise=int(f_data.get("amount_paise", 0)),
                        currency="INR",
                        applicable_group=f_data.get("applicable_group", "indian_adult"),
                        source_url=f_data.get("source_url") or d_data.get("source_url"),
                        notes=f_data.get("notes"),
                        verification_status=f_data.get("verification_status", "estimated"),
                        observed_at=now,
                    )
                )

        for acc_data in accoms:
            session.add(
                Accommodation(
                    destination_id=dest.id,
                    name=acc_data["name"],
                    accommodation_type=acc_data.get("accommodation_type", "hotel"),
                    indicative_price_paise=acc_data.get("indicative_price_paise"),
                    currency="INR",
                    occupancy_basis=acc_data.get("occupancy_basis", "per_room_per_night"),
                    max_guests=int(acc_data.get("max_guests", 2)),
                    verification_status=acc_data.get("verification_status", "estimated"),
                    source_url=acc_data.get("source_url"),
                    last_verified_at=now,
                )
            )

        for sc in d_data.get("seasonal_conditions", []):
            session.add(
                SeasonalCondition(
                    destination_id=dest.id,
                    month=int(sc["month"]),
                    weather_summary=sc.get("weather_summary", ""),
                    crowd_level=sc.get("crowd_level", "unknown"),
                    crowd_evidence=sc.get("crowd_evidence", "historical_seasonal"),
                    accessibility_status=sc.get("accessibility_status", "accessible"),
                    risk_notes=sc.get("risk_notes"),
                    last_verified_at=now,
                )
            )

        for t_key, origin_name in _HUB_MAP.items():
            t_dict = d_data.get(t_key)
            if not isinstance(t_dict, dict):
                continue
            for mode, val in t_dict.items():
                if mode.startswith("duration_") or not isinstance(val, int):
                    continue
                session.add(
                    TransportOption(
                        origin_name=origin_name,
                        destination_name=dest.name,
                        transport_type=mode,
                        estimated_price_paise=val,
                        currency="INR",
                        price_basis="per_person",
                        estimated_duration_minutes=t_dict.get(f"duration_{mode}"),
                        verification_status="estimated",
                        observed_at=now,
                    )
                )

        inserted += 1

    await session.flush()
    return inserted


async def seed_if_empty(session: AsyncSession) -> int:
    count = (await session.execute(select(func.count(Destination.id)))).scalar() or 0
    if count > 0:
        return 0
    inserted = await seed_database_session(session)
    await session.commit()
    logger.info("Seeded %d curated Indian destinations into database.", inserted)
    return inserted
