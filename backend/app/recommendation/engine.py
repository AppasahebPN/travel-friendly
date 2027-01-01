"""TripWise AI — Deterministic Destination Recommendation Engine.

Scores candidates using weighted criteria. No LLM involved in ranking.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Set
from datetime import date


@dataclass
class CandidateDestination:
    """Input data for a single destination candidate."""
    id: int
    name: str
    slug: str
    state: str
    region: Optional[str]
    destination_type: str
    tags: List[str]
    latitude: float
    longitude: float
    best_months: List[int]
    average_recommended_days: int
    is_hidden_gem: bool
    seasonal_risks: Optional[dict]
    image_url: Optional[str]

    # Cost data (paise)
    estimated_transport_paise: int = 0
    estimated_daily_cost_paise: int = 0
    estimated_accommodation_paise: int = 0

    # Seasonal
    crowd_level: str = "unknown"
    crowd_evidence: str = "unknown"
    weather_summary: str = ""
    accessibility_status: str = "accessible"
    risk_notes: Optional[str] = None

    # Computed by engine
    estimated_total_per_person_paise: int = 0
    travel_duration_minutes: int = 0


@dataclass
class ScoredCandidate:
    """A destination with its computed recommendation scores."""
    candidate: CandidateDestination
    budget_score: float = 0.0
    interest_score: float = 0.0
    seasonal_score: float = 0.0
    convenience_score: float = 0.0
    crowd_score: float = 0.0
    total_score: float = 0.0
    match_reason: str = ""
    warnings: List[str] = field(default_factory=list)
    is_rejected: bool = False
    rejection_reason: Optional[str] = None


# Default weights (configurable)
DEFAULT_WEIGHTS = {
    "budget": 0.30,
    "interest": 0.25,
    "seasonal": 0.20,
    "convenience": 0.15,
    "crowd": 0.10,
}


def _budget_score(
    estimated_per_person_paise: int,
    budget_per_person_paise: int,
) -> float:
    """Score 0-1 based on how well trip fits the budget.

    Perfect fit (exact budget) = 1.0
    Under 50% of budget = 0.9 (great deal)
    Over budget by 20% = 0.3
    Over budget by 50%+ = 0.0
    """
    if budget_per_person_paise <= 0:
        return 0.0
    if estimated_per_person_paise <= 0:
        return 0.5  # Unknown cost

    ratio = estimated_per_person_paise / budget_per_person_paise

    if ratio <= 0.5:
        return 0.9  # Very affordable
    elif ratio <= 0.8:
        return 1.0  # Sweet spot
    elif ratio <= 1.0:
        return 0.95  # Good fit
    elif ratio <= 1.2:
        return 0.5   # Slightly over
    elif ratio <= 1.5:
        return 0.2   # Significantly over
    else:
        return 0.0   # Way over budget


def _interest_score(
    destination_tags: List[str],
    destination_type: str,
    user_interests: List[str],
) -> float:
    """Score 0-1 based on interest overlap."""
    if not user_interests:
        return 0.5  # No preference = neutral

    all_dest_tags = set(t.lower() for t in destination_tags)
    all_dest_tags.add(destination_type.lower())

    user_set = set(i.lower() for i in user_interests)
    overlap = all_dest_tags & user_set

    if not overlap:
        return 0.1
    return min(1.0, len(overlap) / max(len(user_set), 1))


def _seasonal_score(
    best_months: List[int],
    travel_month: int,
    accessibility_status: str,
) -> float:
    """Score 0-1 based on seasonal suitability."""
    if accessibility_status in ("closed", "inaccessible"):
        return 0.0

    if not best_months:
        return 0.5  # No data

    if travel_month in best_months:
        return 1.0

    # How many months away from best period
    min_distance = min(
        min(abs(travel_month - m), 12 - abs(travel_month - m))
        for m in best_months
    )
    if min_distance == 1:
        return 0.6
    elif min_distance == 2:
        return 0.3
    return 0.1


def _convenience_score(
    travel_duration_minutes: int,
    max_acceptable_minutes: int = 720,  # 12 hours
) -> float:
    """Score 0-1 based on travel convenience."""
    if travel_duration_minutes <= 0:
        return 0.5  # Unknown

    if travel_duration_minutes <= 180:  # 3 hours
        return 1.0
    elif travel_duration_minutes <= 360:  # 6 hours
        return 0.8
    elif travel_duration_minutes <= 720:  # 12 hours
        return 0.5
    elif travel_duration_minutes <= 1440:  # 24 hours
        return 0.2
    return 0.05


def _crowd_score(
    crowd_level: str,
    user_crowd_preference: str,
) -> float:
    """Score 0-1 based on crowd preference match."""
    if user_crowd_preference == "any":
        return 0.7

    crowd_values = {
        "very_low": 1, "low": 2, "moderate": 3, "high": 4, "very_high": 5, "unknown": 3
    }
    level = crowd_values.get(crowd_level, 3)

    if user_crowd_preference == "low":
        if level <= 2:
            return 1.0
        elif level == 3:
            return 0.5
        return 0.1
    elif user_crowd_preference == "moderate":
        if level == 3:
            return 1.0
        elif level in (2, 4):
            return 0.6
        return 0.3

    return 0.5  # Unknown preference


def _estimate_total_per_person(
    candidate: CandidateDestination,
    duration_days: int,
    traveler_count: int,
) -> int:
    """Quick per-person cost estimate for ranking."""
    transport = candidate.estimated_transport_paise * 2  # round trip
    accommodation = candidate.estimated_accommodation_paise * max(duration_days - 1, 1)
    # Accommodation shared
    if traveler_count > 1:
        import math
        accommodation = math.ceil(accommodation / min(traveler_count, 2))  # Assume 2 per room max
    daily_food = 50000  # ₹500/day default
    daily_local = 20000  # ₹200/day default
    food_local = (daily_food + daily_local) * duration_days
    return transport + accommodation + food_local


def recommend_destinations(
    candidates: List[CandidateDestination],
    budget_per_person_paise: int,
    user_interests: List[str],
    travel_month: int,
    duration_days: int,
    traveler_count: int = 1,
    crowd_preference: str = "any",
    max_results: int = 5,
    weights: Optional[Dict[str, float]] = None,
) -> List[ScoredCandidate]:
    """Score and rank destination candidates.

    Args:
        candidates: List of candidate destinations with cost data.
        budget_per_person_paise: Per-person budget in paise.
        user_interests: List of interest tags.
        travel_month: Month (1-12) of intended travel.
        duration_days: Requested trip duration.
        traveler_count: Number of travelers.
        crowd_preference: "low", "moderate", or "any".
        max_results: Max destinations to return.
        weights: Optional custom weights.

    Returns:
        Sorted list of ScoredCandidate (best first).
    """
    w = weights or DEFAULT_WEIGHTS

    scored: List[ScoredCandidate] = []

    for c in candidates:
        sc = ScoredCandidate(candidate=c)

        # ── Hard constraints ─────────────────────────────
        # Reject if inaccessible
        if c.accessibility_status in ("closed", "inaccessible"):
            sc.is_rejected = True
            sc.rejection_reason = f"Destination is {c.accessibility_status} during this period."
            scored.append(sc)
            continue

        # Duration check
        if c.average_recommended_days > duration_days + 2:
            sc.warnings.append(
                f"This destination typically needs {c.average_recommended_days} days, "
                f"but you have {duration_days} days."
            )

        # Estimate total cost
        c.estimated_total_per_person_paise = _estimate_total_per_person(
            c, duration_days, traveler_count
        )

        # ── Scoring ──────────────────────────────────────
        sc.budget_score = _budget_score(
            c.estimated_total_per_person_paise, budget_per_person_paise
        )
        sc.interest_score = _interest_score(
            c.tags, c.destination_type, user_interests
        )
        sc.seasonal_score = _seasonal_score(
            c.best_months, travel_month, c.accessibility_status
        )
        sc.convenience_score = _convenience_score(c.travel_duration_minutes)
        sc.crowd_score = _crowd_score(c.crowd_level, crowd_preference)

        # Weighted total
        sc.total_score = (
            sc.budget_score * w["budget"]
            + sc.interest_score * w["interest"]
            + sc.seasonal_score * w["seasonal"]
            + sc.convenience_score * w["convenience"]
            + sc.crowd_score * w["crowd"]
        )

        # ── Match reason ─────────────────────────────────
        reasons = []
        if sc.budget_score >= 0.8:
            reasons.append("fits your budget")
        if sc.interest_score >= 0.5:
            matching = set(t.lower() for t in c.tags) & set(i.lower() for i in user_interests)
            if matching:
                reasons.append(f"matches your interest in {', '.join(sorted(matching))}")
        if sc.seasonal_score >= 0.8:
            reasons.append("ideal for this season")
        if sc.convenience_score >= 0.7:
            reasons.append("convenient to reach")
        if c.is_hidden_gem:
            reasons.append("a lesser-known gem worth exploring")

        if reasons:
            sc.match_reason = "Recommended because it " + ", ".join(reasons) + "."
        else:
            sc.match_reason = "Matches some of your preferences."

        # Budget warning
        if sc.budget_score < 0.3:
            sc.warnings.append(
                f"Estimated cost ₹{c.estimated_total_per_person_paise / 100:,.0f}/person "
                f"may exceed your budget of ₹{budget_per_person_paise / 100:,.0f}/person."
            )

        scored.append(sc)

    # Sort: non-rejected first, then by total_score desc
    valid = [s for s in scored if not s.is_rejected]
    valid.sort(key=lambda s: s.total_score, reverse=True)

    return valid[:max_results]
