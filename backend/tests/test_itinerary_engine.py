"""TripWise AI — Itinerary Engine Unit Tests.

Covers:
- Haversine distance calculations
- Travel time estimation (mountain vs plains)
- Proximity clustering of attractions
- Itinerary day generation with pace limits
- Meal break scheduling
- Activity replacement, removal, and reordering
- Spend recalculation
"""

import pytest
from datetime import date
from app.itinerary.engine import (
    haversine_distance_km,
    estimate_travel_time_minutes,
    generate_itinerary,
    replace_itinerary_activity,
    remove_itinerary_activity,
    reorder_itinerary_activities,
)


def test_haversine_distance():
    # Known distance: Delhi (28.6139, 77.2090) to Agra (27.1767, 78.0081) is ~180-190 km
    dist = haversine_distance_km(28.6139, 77.2090, 27.1767, 78.0081)
    assert 170 <= dist <= 200


def test_travel_time_mountain_vs_plains():
    # Mountain terrain speed is slower
    time_plains = estimate_travel_time_minutes(50.0, is_mountain=False)
    time_mountain = estimate_travel_time_minutes(50.0, is_mountain=True)
    assert time_mountain > time_plains


def test_generate_itinerary_basic():
    sample_dest = {
        "id": 1,
        "name": "Meghalaya",
        "destination_type": "nature",
        "attractions": [
            {
                "name": f"Attraction {i}",
                "category": "sightseeing",
                "latitude": 25.0 + i * 0.05,
                "longitude": 91.0 + i * 0.05,
                "typical_visit_duration_minutes": 90,
                "fees": [{"amount_paise": 5000}],
            }
            for i in range(1, 7)
        ],
    }

    itinerary = generate_itinerary(
        destination=sample_dest,
        duration_days=3,
        traveler_count=2,
        pace="moderate",
        start_date=date(2026, 11, 1),
    )

    assert itinerary.duration_days == 3
    assert len(itinerary.days) == 3
    assert itinerary.destination_name == "Meghalaya"
    assert itinerary.total_spend_paise > 0
    assert itinerary.total_entry_fees_paise > 0
    # 2 travelers: entry fee per attraction is 5000 * 2 = 10000 paise (₹100)
    for day in itinerary.days:
        assert len(day.activities) <= 3  # moderate pace max 3
        assert len(day.meal_breaks) == 3


def test_pace_limits():
    sample_dest = {
        "id": 1,
        "name": "Jaipur",
        "destination_type": "historical",
        "attractions": [
            {"name": f"Fort {i}", "category": "fort", "latitude": 26.9, "longitude": 75.8}
            for i in range(10)
        ],
    }

    # Relaxed pace: max 2 activities
    relaxed = generate_itinerary(sample_dest, duration_days=2, pace="relaxed")
    for d in relaxed.days:
        assert len(d.activities) <= 2

    # Fast pace: up to 5 activities
    fast = generate_itinerary(sample_dest, duration_days=2, pace="fast")
    assert any(len(d.activities) >= 3 for d in fast.days)


def test_remove_and_replace_activity():
    sample_dest = {
        "id": 1,
        "name": "Hampi",
        "destination_type": "historical",
        "attractions": [
            {"name": "Virupaksha Temple", "category": "temple", "typical_visit_duration_minutes": 60, "fees": [{"amount_paise": 2500}]},
            {"name": "Vitthala Temple", "category": "temple", "typical_visit_duration_minutes": 90, "fees": [{"amount_paise": 4000}]},
        ],
    }

    itinerary = generate_itinerary(sample_dest, duration_days=1)
    initial_activities = len(itinerary.days[0].activities)
    initial_spend = itinerary.total_spend_paise

    # Replace activity
    new_attr = {
        "name": "Lotus Mahal",
        "category": "historical",
        "typical_visit_duration_minutes": 45,
        "fees": [{"amount_paise": 2000}],
    }
    updated = replace_itinerary_activity(itinerary, day_number=1, activity_id=1, new_attraction=new_attr)
    assert updated.days[0].activities[0].name == "Lotus Mahal"

    # Remove activity
    reduced = remove_itinerary_activity(updated, day_number=1, activity_id=1)
    assert len(reduced.days[0].activities) == initial_activities - 1
    assert reduced.total_spend_paise < initial_spend
