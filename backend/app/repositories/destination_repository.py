"""TripWise AI — Destination, Attraction, Accommodation & Transport Repository."""

from __future__ import annotations

import math
from typing import List, Optional, Tuple

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.itinerary.engine import haversine_distance_km
from app.models.models import (
    Accommodation,
    Attraction,
    Destination,
    PriceObservation,
    PublishStatus,
    SeasonalCondition,
    TransportOption,
)


class DestinationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_destinations(
        self,
        region: Optional[str] = None,
        state: Optional[str] = None,
        destination_type: Optional[str] = None,
        interest: Optional[str] = None,
        is_hidden_gem: Optional[bool] = None,
        search: Optional[str] = None,
        max_budget_per_day_paise: Optional[int] = None,
        max_duration_days: Optional[int] = None,
        season_month: Optional[int] = None,
        crowd_level: Optional[str] = None,
        difficulty_level: Optional[str] = None,
        sort_by: str = "id",
        limit: int = 100,
        offset: int = 0,
    ) -> Tuple[List[Destination], int]:
        """List published destinations with filtering, search, sorting, and pagination."""
        stmt = select(Destination).where(
            Destination.published_status == PublishStatus.PUBLISHED.value
        )

        if region:
            stmt = stmt.where(func.lower(Destination.region).contains(region.strip().lower()))
        if state:
            stmt = stmt.where(func.lower(Destination.state).contains(state.strip().lower()))
        if destination_type:
            stmt = stmt.where(func.lower(Destination.destination_type) == destination_type.strip().lower())
        if is_hidden_gem is not None:
            stmt = stmt.where(Destination.is_hidden_gem == is_hidden_gem)
        if max_budget_per_day_paise is not None:
            stmt = stmt.where(Destination.average_daily_budget_paise <= max_budget_per_day_paise)
        if max_duration_days is not None:
            stmt = stmt.where(Destination.average_recommended_days <= max_duration_days)
        if difficulty_level:
            stmt = stmt.where(func.lower(Destination.difficulty_level) == difficulty_level.strip().lower())
        if search:
            term = search.strip().lower()
            stmt = stmt.where(
                or_(
                    func.lower(Destination.name).contains(term),
                    func.lower(Destination.state).contains(term),
                    func.lower(Destination.region).contains(term),
                    func.lower(Destination.description).contains(term),
                )
            )

        # Sorting
        order_map = {
            "name": asc(Destination.name),
            "budget_asc": asc(Destination.average_daily_budget_paise),
            "budget_desc": desc(Destination.average_daily_budget_paise),
            "duration_asc": asc(Destination.average_recommended_days),
            "duration_desc": desc(Destination.average_recommended_days),
            "hidden_gems": desc(Destination.is_hidden_gem),
            "id": asc(Destination.id),
        }
        stmt = stmt.order_by(order_map.get(sort_by, asc(Destination.id)), asc(Destination.id))

        # Eager-load seasonal conditions if month/crowd filtering is requested
        if season_month is not None or crowd_level is not None:
            stmt = stmt.options(selectinload(Destination.seasonal_conditions))

        result = await self.db.execute(stmt)
        rows = list(result.scalars().unique().all())

        # Dialect-safe JSON tag/month filtering & seasonal crowd filtering
        if interest:
            interest_l = interest.strip().lower()
            rows = [
                d for d in rows
                if d.tags and any(interest_l == str(t).lower() or interest_l in str(t).lower() for t in d.tags)
            ]

        if season_month is not None:
            filtered = []
            for d in rows:
                months = (d.best_months or {}).get("months", []) if isinstance(d.best_months, dict) else []
                if season_month in months:
                    filtered.append(d)
            rows = filtered

        if crowd_level:
            cl = crowd_level.strip().lower()
            target_month = season_month or 11
            filtered = []
            for d in rows:
                conds = d.seasonal_conditions or []
                match = next((c for c in conds if c.month == target_month), None)
                if match and match.crowd_level.lower() == cl:
                    filtered.append(d)
            rows = filtered

        total = len(rows)
        paged = rows[offset: offset + limit]
        return paged, total

    async def get_all_with_relations(self) -> List[Destination]:
        """Fetch all published destinations with attractions, fees, stays, and seasonal data."""
        stmt = (
            select(Destination)
            .where(Destination.published_status == PublishStatus.PUBLISHED.value)
            .options(
                selectinload(Destination.attractions).selectinload(Attraction.fees),
                selectinload(Destination.accommodations),
                selectinload(Destination.seasonal_conditions),
            )
            .order_by(asc(Destination.id))
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())

    async def get_destination_by_id(self, destination_id: int) -> Optional[Destination]:
        stmt = (
            select(Destination)
            .where(Destination.id == destination_id)
            .options(
                selectinload(Destination.attractions).selectinload(Attraction.fees),
                selectinload(Destination.accommodations),
                selectinload(Destination.seasonal_conditions),
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_destination_by_slug(self, slug: str) -> Optional[Destination]:
        stmt = (
            select(Destination)
            .where(Destination.slug == slug)
            .options(
                selectinload(Destination.attractions).selectinload(Attraction.fees),
                selectinload(Destination.accommodations),
                selectinload(Destination.seasonal_conditions),
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_attractions(self, destination_id: int) -> List[Attraction]:
        stmt = (
            select(Attraction)
            .where(Attraction.destination_id == destination_id)
            .options(selectinload(Attraction.fees))
            .order_by(asc(Attraction.id))
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())

    async def get_accommodations(self, destination_id: int) -> List[Accommodation]:
        stmt = (
            select(Accommodation)
            .where(Accommodation.destination_id == destination_id)
            .order_by(asc(Accommodation.indicative_price_paise), asc(Accommodation.id))
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_seasonal_conditions(self, destination_id: int) -> List[SeasonalCondition]:
        stmt = (
            select(SeasonalCondition)
            .where(SeasonalCondition.destination_id == destination_id)
            .order_by(asc(SeasonalCondition.month))
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_transport_options(
        self,
        origin_city: str,
        destination_name: str,
    ) -> List[TransportOption]:
        """Look up transport options by origin & destination (normalized alias matching)."""
        origin_norm = _normalize_city(origin_city)
        dest_l = destination_name.strip().lower()

        stmt = select(TransportOption).where(
            func.lower(TransportOption.destination_name) == dest_l
        )
        result = await self.db.execute(stmt)
        all_for_dest = list(result.scalars().all())

        # Exact normalized origin match first
        exact = [t for t in all_for_dest if _normalize_city(t.origin_name) == origin_norm]
        if exact:
            return sorted(exact, key=lambda x: x.estimated_price_paise or 10**12)

        # Fallback: return cheapest available per transport_type from seeded hub cities
        by_type: dict[str, TransportOption] = {}
        for t in all_for_dest:
            existing = by_type.get(t.transport_type)
            if existing is None or (t.estimated_price_paise or 10**12) < (existing.estimated_price_paise or 10**12):
                by_type[t.transport_type] = t
        return sorted(by_type.values(), key=lambda x: x.estimated_price_paise or 10**12)

    async def get_nearby_destinations(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 350.0,
        limit: int = 10,
    ) -> List[tuple[Destination, float]]:
        """Geographic radius search using bounding-box prefilter + Haversine distance.

        Compatible with both PostgreSQL (uses indexed lat/lon bounds) and SQLite.
        """
        lat_delta = radius_km / 111.0
        lon_delta = radius_km / max(111.0 * math.cos(math.radians(latitude)), 1.0)
        stmt = select(Destination).where(
            Destination.published_status == PublishStatus.PUBLISHED.value,
            Destination.latitude.between(latitude - lat_delta, latitude + lat_delta),
            Destination.longitude.between(longitude - lon_delta, longitude + lon_delta),
        )
        result = await self.db.execute(stmt)
        candidates = list(result.scalars().all())

        ranked = []
        for dest in candidates:
            dist = haversine_distance_km(latitude, longitude, dest.latitude, dest.longitude)
            if dist <= radius_km:
                ranked.append((dest, dist))
        ranked.sort(key=lambda pair: pair[1])
        return ranked[:limit]

    async def record_price_observation(
        self,
        entity_type: str,
        entity_id: int,
        provider: str,
        price_type: str,
        amount_paise: int,
        price_basis: str,
        confidence: str = "estimated",
        source_url: Optional[str] = None,
    ) -> PriceObservation:
        obs = PriceObservation(
            entity_type=entity_type,
            entity_id=entity_id,
            provider=provider,
            price_type=price_type,
            amount_paise=amount_paise,
            price_basis=price_basis,
            confidence=confidence,
            source_url=source_url,
        )
        self.db.add(obs)
        await self.db.flush()
        return obs

    async def get_price_observations(
        self,
        entity_type: str,
        entity_id: int,
        limit: int = 20,
    ) -> List[PriceObservation]:
        stmt = (
            select(PriceObservation)
            .where(
                PriceObservation.entity_type == entity_type,
                PriceObservation.entity_id == entity_id,
            )
            .order_by(desc(PriceObservation.observed_at))
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())


def _normalize_city(city: str) -> str:
    c = city.strip().lower()
    aliases = {
        "delhi": "new delhi",
        "ndls": "new delhi",
        "bangalore": "bengaluru",
        "blr": "bengaluru",
        "bombay": "mumbai",
        "calcutta": "kolkata",
        "madras": "chennai",
        "hyd": "hyderabad",
    }
    return aliases.get(c, c)
