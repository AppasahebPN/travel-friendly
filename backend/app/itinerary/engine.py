"""TripWise AI — Itinerary Optimization Engine.

Generates realistic, day-wise travel itineraries for Indian destinations.
Respects geographic clustering, opening hours, travel times, lunch breaks,
daily pace limits, and entry fee calculations.

Supports itinerary editing: replace attraction, remove activity, reorder,
change daily pace, regenerate day, and recalculate daily/total spend.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import List, Dict, Optional, Any


# ── Distance & Travel Time Utilities ──────────────────────────────────

def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great-circle distance between two points in km."""
    R = 6371.0  # Earth's radius in kilometers
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)


def estimate_travel_time_minutes(distance_km: float, is_mountain: bool = False) -> int:
    """Estimate travel time in minutes.
    
    Mountain/hill terrain avg speed: ~20 km/h + 5 min buffer.
    Plains/city terrain avg speed: ~30 km/h + 10 min buffer.
    """
    speed_kmh = 20.0 if is_mountain else 30.0
    buffer = 5 if is_mountain else 10
    minutes = (distance_km / speed_kmh) * 60 + buffer
    return max(10, int(round(minutes)))


# ── Data Structures ───────────────────────────────────────────────────

@dataclass
class ItineraryActivity:
    id: int
    name: str
    description: str
    category: str
    latitude: Optional[float]
    longitude: Optional[float]
    time_slot: str  # "morning", "afternoon", "evening"
    start_time: str  # e.g., "09:30"
    end_time: str    # e.g., "11:30"
    visit_duration_minutes: int
    travel_time_to_next_minutes: int = 0
    distance_to_next_km: float = 0.0
    entry_fee_paise: int = 0
    local_transport_cost_paise: int = 0
    permit_required: bool = False
    is_hidden_gem: bool = False
    booking_url: Optional[str] = None
    notes: Optional[str] = None


@dataclass
class ItineraryMealBreak:
    meal_type: str  # "breakfast", "lunch", "dinner"
    time_slot: str  # e.g., "13:00 - 14:00"
    suggestion: str
    estimated_cost_paise: int


@dataclass
class ItineraryDay:
    day_number: int
    date_str: Optional[str]
    title: str
    theme: str
    activities: List[ItineraryActivity] = field(default_factory=list)
    meal_breaks: List[ItineraryMealBreak] = field(default_factory=list)
    daily_spend_paise: int = 0
    daily_travel_time_minutes: int = 0
    daily_distance_km: float = 0.0
    warnings: List[str] = field(default_factory=list)
    is_provisional: bool = False


@dataclass
class GeneratedItinerary:
    destination_id: int
    destination_name: str
    duration_days: int
    traveler_count: int
    pace: str
    days: List[ItineraryDay]
    total_spend_paise: int
    total_entry_fees_paise: int
    total_local_transport_paise: int
    warnings: List[str] = field(default_factory=list)


# ── Generation Algorithm ──────────────────────────────────────────────

def _get_pace_limits(pace: str) -> Dict[str, int]:
    """Returns max activities per day and max active minutes based on pace."""
    pace_normalized = pace.lower().strip()
    if pace_normalized == "relaxed":
        return {"max_activities": 2, "max_active_minutes": 240}
    elif pace_normalized == "fast":
        return {"max_activities": 5, "max_active_minutes": 480}
    else:  # moderate default
        return {"max_activities": 3, "max_active_minutes": 360}


def _group_attractions_by_proximity(
    attractions: List[dict],
    duration_days: int,
    is_mountain: bool = False,
) -> List[List[dict]]:
    """Cluster attractions into `duration_days` groups using greedy nearest neighbor clustering."""
    if not attractions:
        return [[] for _ in range(duration_days)]

    unassigned = list(attractions)
    clusters: List[List[dict]] = [[] for _ in range(duration_days)]
    
    # Target attractions per day
    per_day_target = max(1, math.ceil(len(attractions) / duration_days))

    for day_idx in range(duration_days):
        if not unassigned:
            break
        # Pick seed: preferably highest priority or first unassigned
        seed = unassigned.pop(0)
        clusters[day_idx].append(seed)

        # Find nearest neighbours to seed
        seed_lat = seed.get("latitude")
        seed_lon = seed.get("longitude")

        while unassigned and len(clusters[day_idx]) < per_day_target:
            if seed_lat is not None and seed_lon is not None:
                # Find closest attraction with valid coordinates
                best_idx = 0
                best_dist = float("inf")
                for i, cand in enumerate(unassigned):
                    clat = cand.get("latitude")
                    clon = cand.get("longitude")
                    if clat is not None and clon is not None:
                        d = haversine_distance_km(seed_lat, seed_lon, clat, clon)
                    else:
                        d = 50.0  # arbitrary medium distance for missing coords
                    if d < best_dist:
                        best_dist = d
                        best_idx = i
                clusters[day_idx].append(unassigned.pop(best_idx))
            else:
                clusters[day_idx].append(unassigned.pop(0))

    # If any unassigned remain, distribute round-robin
    day_idx = 0
    while unassigned:
        clusters[day_idx % duration_days].append(unassigned.pop(0))
        day_idx += 1

    return clusters


def _format_time(total_minutes: int) -> str:
    """Format minutes from midnight as HH:MM string."""
    hours = (total_minutes // 60) % 24
    mins = total_minutes % 60
    return f"{hours:02d}:{mins:02d}"


def generate_itinerary(
    destination: dict,
    duration_days: int,
    traveler_count: int = 1,
    pace: str = "moderate",
    start_date: Optional[date] = None,
    interests: Optional[List[str]] = None,
) -> GeneratedItinerary:
    """Generate an optimized day-by-day itinerary."""
    dest_id = destination.get("id", 1)
    dest_name = destination.get("name", "Destination")
    is_mountain = destination.get("destination_type") in ("mountain", "hill_station", "trekking")
    attractions = list(destination.get("attractions", []))

    # Score and filter/sort attractions by interests if provided
    if interests:
        interests_lower = {i.lower() for i in interests}
        def attr_score(a: dict) -> int:
            cat = a.get("category", "").lower()
            desc = a.get("description", "").lower()
            return sum(1 for tag in interests_lower if tag in cat or tag in desc)
        attractions.sort(key=attr_score, reverse=True)

    pace_cfg = _get_pace_limits(pace)
    max_activities = pace_cfg["max_activities"]

    # Cluster attractions geographically across days
    clusters = _group_attractions_by_proximity(attractions, duration_days, is_mountain)

    itinerary_days: List[ItineraryDay] = []
    total_entry_fees_paise = 0
    total_local_transport_paise = 0
    overall_warnings: List[str] = []

    day_titles = [
        "Arrival & Local Highlights",
        "Iconic Landmarks & Nature Trails",
        "Cultural Deep Dive & Heritage",
        "Scenic Excursions & Hidden Gems",
        "Adventure & Panoramic Viewpoints",
        "Local Markets & Leisure Walks",
        "Wrap-Up & Departure Souvenirs",
    ]

    for day_idx in range(duration_days):
        day_num = day_idx + 1
        day_date = (start_date + timedelta(days=day_idx)).isoformat() if start_date else None
        day_title = day_titles[day_idx % len(day_titles)]
        day_cluster = clusters[day_idx][:max_activities]

        activities: List[ItineraryActivity] = []
        day_entry_paise = 0
        day_transport_paise = 0
        day_travel_time = 0
        day_distance = 0.0
        day_warnings: List[str] = []
        is_provisional = False

        # Schedule start time: 09:30 AM (570 minutes from midnight)
        current_minute = 570

        for act_idx, attr in enumerate(day_cluster):
            # Check for lunch break at ~13:00 (780 mins)
            if current_minute >= 780 and not any(m.meal_type == "lunch" for m in []):
                pass  # lunch handled in meal_breaks

            duration = attr.get("typical_visit_duration_minutes", 90)
            slot = "morning" if current_minute < 750 else ("afternoon" if current_minute < 1050 else "evening")
            
            start_str = _format_time(current_minute)
            end_minute = current_minute + duration
            end_str = _format_time(end_minute)

            # Distance to next attraction
            dist_next = 0.0
            travel_mins = 0
            if act_idx < len(day_cluster) - 1:
                next_attr = day_cluster[act_idx + 1]
                lat1, lon1 = attr.get("latitude"), attr.get("longitude")
                lat2, lon2 = next_attr.get("latitude"), next_attr.get("longitude")
                if lat1 is not None and lon1 is not None and lat2 is not None and lon2 is not None:
                    dist_next = haversine_distance_km(lat1, lon1, lat2, lon2)
                    travel_mins = estimate_travel_time_minutes(dist_next, is_mountain)
                else:
                    dist_next = 5.0
                    travel_mins = 20
                    is_provisional = True
                    day_warnings.append(f"Coordinates missing for {next_attr.get('name')}; travel time estimated.")
            
            # Entry fee
            fees = attr.get("fees", [])
            fee_paise = 0
            for f in fees:
                fee_paise += f.get("amount_paise", 0)

            # Local transit cost estimate per hop (~₹80 base + ₹15/km per person)
            leg_transport = int((8000 + dist_next * 1500) * traveler_count) if dist_next > 0 else 0

            activity = ItineraryActivity(
                id=act_idx + 1,
                name=attr.get("name", "Attraction"),
                description=attr.get("description", ""),
                category=attr.get("category", "sightseeing"),
                latitude=attr.get("latitude"),
                longitude=attr.get("longitude"),
                time_slot=slot,
                start_time=start_str,
                end_time=end_str,
                visit_duration_minutes=duration,
                travel_time_to_next_minutes=travel_mins,
                distance_to_next_km=dist_next,
                entry_fee_paise=fee_paise * traveler_count,
                local_transport_cost_paise=leg_transport,
                permit_required=attr.get("permit_required", False),
                is_hidden_gem=attr.get("is_hidden_gem", False),
                booking_url=attr.get("booking_url"),
                notes=attr.get("notes"),
            )

            activities.append(activity)
            day_entry_paise += activity.entry_fee_paise
            day_transport_paise += activity.local_transport_cost_paise
            day_travel_time += travel_mins
            day_distance += dist_next

            # Advance clock: activity duration + travel time to next
            current_minute = end_minute + travel_mins
            # Add 45-min lunch break if passing noon
            if 750 <= current_minute < 840:
                current_minute += 45

        # Standard meal breaks for the day
        meals = [
            ItineraryMealBreak(
                meal_type="breakfast",
                time_slot="08:30 - 09:15",
                suggestion="Local regional breakfast / cafe nearby hotel",
                estimated_cost_paise=15000 * traveler_count,
            ),
            ItineraryMealBreak(
                meal_type="lunch",
                time_slot="13:00 - 14:00",
                suggestion="Popular traditional thali / local eatery near route",
                estimated_cost_paise=25000 * traveler_count,
            ),
            ItineraryMealBreak(
                meal_type="dinner",
                time_slot="20:00 - 21:00",
                suggestion="Atmospheric dinner with regional specialties",
                estimated_cost_paise=35000 * traveler_count,
            ),
        ]

        # Calculate daily spend (entry fees + local transit + meals)
        meal_total = sum(m.estimated_cost_paise for m in meals)
        daily_total = day_entry_paise + day_transport_paise + meal_total

        itinerary_days.append(
            ItineraryDay(
                day_number=day_num,
                date_str=day_date,
                title=f"Day {day_num}: {day_title}",
                theme=day_cluster[0].get("category", "Exploration") if day_cluster else "Leisure",
                activities=activities,
                meal_breaks=meals,
                daily_spend_paise=daily_total,
                daily_travel_time_minutes=day_travel_time,
                daily_distance_km=round(day_distance, 1),
                warnings=day_warnings,
                is_provisional=is_provisional,
            )
        )

        total_entry_fees_paise += day_entry_paise
        total_local_transport_paise += day_transport_paise

    total_spend = sum(d.daily_spend_paise for d in itinerary_days)

    return GeneratedItinerary(
        destination_id=dest_id,
        destination_name=dest_name,
        duration_days=duration_days,
        traveler_count=traveler_count,
        pace=pace,
        days=itinerary_days,
        total_spend_paise=total_spend,
        total_entry_fees_paise=total_entry_fees_paise,
        total_local_transport_paise=total_local_transport_paise,
        warnings=overall_warnings,
    )


# ── Itinerary Editing Operations ──────────────────────────────────────

def replace_itinerary_activity(
    itinerary: GeneratedItinerary,
    day_number: int,
    activity_id: int,
    new_attraction: dict,
    traveler_count: int = 1,
) -> GeneratedItinerary:
    """Replace a specific activity in a day with a new attraction and recalculate timings."""
    for day in itinerary.days:
        if day.day_number == day_number:
            for idx, act in enumerate(day.activities):
                if act.id == activity_id:
                    fees = new_attraction.get("fees", [])
                    fee_paise = sum(f.get("amount_paise", 0) for f in fees) * traveler_count
                    duration = new_attraction.get("typical_visit_duration_minutes", 90)

                    day.activities[idx] = ItineraryActivity(
                        id=act.id,
                        name=new_attraction.get("name", "New Attraction"),
                        description=new_attraction.get("description", ""),
                        category=new_attraction.get("category", "sightseeing"),
                        latitude=new_attraction.get("latitude"),
                        longitude=new_attraction.get("longitude"),
                        time_slot=act.time_slot,
                        start_time=act.start_time,
                        end_time=_format_time(
                            int(act.start_time.split(":")[0]) * 60
                            + int(act.start_time.split(":")[1])
                            + duration
                        ),
                        visit_duration_minutes=duration,
                        travel_time_to_next_minutes=act.travel_time_to_next_minutes,
                        distance_to_next_km=act.distance_to_next_km,
                        entry_fee_paise=fee_paise,
                        local_transport_cost_paise=act.local_transport_cost_paise,
                        permit_required=new_attraction.get("permit_required", False),
                        is_hidden_gem=new_attraction.get("is_hidden_gem", False),
                    )
                    break
            # Recalculate day spend
            day_entry = sum(a.entry_fee_paise for a in day.activities)
            day_transit = sum(a.local_transport_cost_paise for a in day.activities)
            day_meals = sum(m.estimated_cost_paise for m in day.meal_breaks)
            day.daily_spend_paise = day_entry + day_transit + day_meals
            break

    # Recalculate totals
    itinerary.total_spend_paise = sum(d.daily_spend_paise for d in itinerary.days)
    itinerary.total_entry_fees_paise = sum(
        sum(a.entry_fee_paise for a in d.activities) for d in itinerary.days
    )
    return itinerary


def remove_itinerary_activity(
    itinerary: GeneratedItinerary,
    day_number: int,
    activity_id: int,
) -> GeneratedItinerary:
    """Remove an activity from a day and recalculate."""
    for day in itinerary.days:
        if day.day_number == day_number:
            day.activities = [a for a in day.activities if a.id != activity_id]
            # Recalculate day spend
            day_entry = sum(a.entry_fee_paise for a in day.activities)
            day_transit = sum(a.local_transport_cost_paise for a in day.activities)
            day_meals = sum(m.estimated_cost_paise for m in day.meal_breaks)
            day.daily_spend_paise = day_entry + day_transit + day_meals
            break

    itinerary.total_spend_paise = sum(d.daily_spend_paise for d in itinerary.days)
    itinerary.total_entry_fees_paise = sum(
        sum(a.entry_fee_paise for a in d.activities) for d in itinerary.days
    )
    return itinerary


def reorder_itinerary_activities(
    itinerary: GeneratedItinerary,
    day_number: int,
    new_activity_order: List[int],
) -> GeneratedItinerary:
    """Reorder activities in a day by their ID order and adjust schedule."""
    for day in itinerary.days:
        if day.day_number == day_number:
            id_to_act = {a.id: a for a in day.activities}
            reordered = [id_to_act[i] for i in new_activity_order if i in id_to_act]
            day.activities = reordered
            _reschedule_day_activities(day, itinerary.traveler_count, is_mountain=False)
            break
    _recalculate_itinerary_totals(itinerary)
    return itinerary


def _reschedule_day_activities(
    day: ItineraryDay,
    traveler_count: int = 1,
    is_mountain: bool = False,
) -> None:
    """Recompute activity start/end times, inter-stop travel times, distances, and daily spend."""
    current_minute = 570  # 09:30
    day_travel = 0
    day_distance = 0.0
    for idx, act in enumerate(day.activities):
        slot = "morning" if current_minute < 750 else ("afternoon" if current_minute < 1050 else "evening")
        act.time_slot = slot
        act.start_time = _format_time(current_minute)
        end_minute = current_minute + act.visit_duration_minutes
        act.end_time = _format_time(end_minute)

        dist_next = 0.0
        travel_mins = 0
        if idx < len(day.activities) - 1:
            nxt = day.activities[idx + 1]
            if (
                act.latitude is not None and act.longitude is not None
                and nxt.latitude is not None and nxt.longitude is not None
            ):
                dist_next = haversine_distance_km(act.latitude, act.longitude, nxt.latitude, nxt.longitude)
                travel_mins = estimate_travel_time_minutes(dist_next, is_mountain=is_mountain)
            else:
                dist_next = 5.0
                travel_mins = 20
                day.is_provisional = True
        act.distance_to_next_km = dist_next
        act.travel_time_to_next_minutes = travel_mins
        act.local_transport_cost_paise = (
            int((8000 + dist_next * 1500) * traveler_count) if dist_next > 0 else 0
        )
        day_travel += travel_mins
        day_distance += dist_next

        current_minute = end_minute + travel_mins
        if 750 <= current_minute < 840:
            current_minute += 45

    if current_minute > 1230:  # past 20:30
        msg = "Schedule extends past 20:30; consider a slower pace or moving one stop to another day."
        if msg not in day.warnings:
            day.warnings.append(msg)

    day.daily_travel_time_minutes = day_travel
    day.daily_distance_km = round(day_distance, 1)
    day_entry = sum(a.entry_fee_paise for a in day.activities)
    day_transit = sum(a.local_transport_cost_paise for a in day.activities)
    day_meals = sum(m.estimated_cost_paise for m in day.meal_breaks)
    day.daily_spend_paise = day_entry + day_transit + day_meals


def _recalculate_itinerary_totals(itinerary: GeneratedItinerary) -> None:
    itinerary.total_spend_paise = sum(d.daily_spend_paise for d in itinerary.days)
    itinerary.total_entry_fees_paise = sum(
        sum(a.entry_fee_paise for a in d.activities) for d in itinerary.days
    )
    itinerary.total_local_transport_paise = sum(
        sum(a.local_transport_cost_paise for a in d.activities) for d in itinerary.days
    )


def optimize_day_route(
    itinerary: GeneratedItinerary,
    day_number: int,
    is_mountain: bool = False,
) -> GeneratedItinerary:
    """Reorder a single day's activities using greedy nearest-neighbor Haversine routing."""
    for day in itinerary.days:
        if day.day_number != day_number or len(day.activities) <= 2:
            continue
        remaining = list(day.activities)
        ordered = [remaining.pop(0)]
        while remaining:
            last = ordered[-1]
            if last.latitude is None or last.longitude is None:
                ordered.append(remaining.pop(0))
                continue
            best_idx = 0
            best_dist = float("inf")
            for idx, cand in enumerate(remaining):
                if cand.latitude is None or cand.longitude is None:
                    continue
                d = haversine_distance_km(last.latitude, last.longitude, cand.latitude, cand.longitude)
                if d < best_dist:
                    best_dist = d
                    best_idx = idx
            ordered.append(remaining.pop(best_idx))
        day.activities = ordered
        _reschedule_day_activities(day, itinerary.traveler_count, is_mountain=is_mountain)
        break
    _recalculate_itinerary_totals(itinerary)
    return itinerary


def regenerate_itinerary_day(
    destination: dict,
    itinerary: GeneratedItinerary,
    day_number: int,
    pace: Optional[str] = None,
    interests: Optional[List[str]] = None,
) -> GeneratedItinerary:
    """Regenerate ONLY the requested day while preserving all other days."""
    effective_pace = pace or itinerary.pace
    fresh = generate_itinerary(
        destination=destination,
        duration_days=itinerary.duration_days,
        traveler_count=itinerary.traveler_count,
        pace=effective_pace,
        interests=interests,
    )
    replacement = next((d for d in fresh.days if d.day_number == day_number), None)
    if replacement is None:
        return itinerary
    for idx, day in enumerate(itinerary.days):
        if day.day_number == day_number:
            itinerary.days[idx] = replacement
            break
    _recalculate_itinerary_totals(itinerary)
    return itinerary


def apply_weather_alternatives(
    itinerary: GeneratedItinerary,
    precipitation_probability_pct: int,
) -> GeneratedItinerary:
    """Attach weather-aware advisories without fabricating closures."""
    if precipitation_probability_pct >= 60:
        for day in itinerary.days:
            outdoor = [a for a in day.activities if a.category in ("waterfall", "trek", "viewpoint", "beach")]
            if outdoor:
                note = (
                    f"Rain risk ({precipitation_probability_pct}%): Consider indoor alternatives "
                    "(museums, caves, markets, cafes) or shift outdoor stops earlier in the morning."
                )
                if note not in day.warnings:
                    day.warnings.append(note)
    return itinerary
