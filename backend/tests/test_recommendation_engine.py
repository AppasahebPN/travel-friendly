"""TripWise AI — Recommendation Engine Unit Tests."""

import pytest
from app.recommendation.engine import (
    CandidateDestination,
    recommend_destinations,
    _budget_score,
    _interest_score,
    _seasonal_score,
    _convenience_score,
    _crowd_score,
)


def _make_candidate(**kwargs) -> CandidateDestination:
    defaults = dict(
        id=1, name="Test Dest", slug="test-dest", state="Karnataka",
        region="South India", destination_type="nature",
        tags=["nature", "waterfall"], latitude=15.0, longitude=76.0,
        best_months=[10, 11, 12, 1, 2, 3],
        average_recommended_days=3, is_hidden_gem=False,
        seasonal_risks=None, image_url=None,
        estimated_transport_paise=50000,
        estimated_accommodation_paise=80000,
        estimated_daily_cost_paise=70000,
        travel_duration_minutes=360,
    )
    defaults.update(kwargs)
    return CandidateDestination(**defaults)


class TestBudgetScore:
    def test_under_budget(self):
        score = _budget_score(300000, 1000000)
        assert score >= 0.9

    def test_good_fit(self):
        score = _budget_score(900000, 1000000)
        assert score >= 0.9

    def test_over_budget(self):
        score = _budget_score(1600000, 1000000)
        assert score == 0.0


class TestInterestScore:
    def test_full_match(self):
        score = _interest_score(["nature", "waterfall"], "nature", ["nature", "waterfall"])
        assert score >= 0.8

    def test_no_match(self):
        score = _interest_score(["historical"], "cultural", ["beach", "adventure"])
        assert score <= 0.2

    def test_empty_interests(self):
        score = _interest_score(["nature"], "nature", [])
        assert score == 0.5


class TestSeasonalScore:
    def test_best_month(self):
        score = _seasonal_score([10, 11, 12], 11, "accessible")
        assert score == 1.0

    def test_adjacent_month(self):
        score = _seasonal_score([10, 11, 12], 1, "accessible")
        assert score == 0.6

    def test_closed(self):
        score = _seasonal_score([6, 7, 8], 7, "closed")
        assert score == 0.0


class TestConvenienceScore:
    def test_short_journey(self):
        score = _convenience_score(120)
        assert score == 1.0

    def test_long_journey(self):
        score = _convenience_score(1500)
        assert score <= 0.1


class TestCrowdScore:
    def test_low_preference_low_crowd(self):
        score = _crowd_score("low", "low")
        assert score == 1.0

    def test_low_preference_high_crowd(self):
        score = _crowd_score("high", "low")
        assert score <= 0.2


class TestRecommendDestinations:
    def test_basic_recommendation(self):
        candidates = [
            _make_candidate(id=1, name="Cheap Beach", estimated_transport_paise=30000, tags=["beach"]),
            _make_candidate(id=2, name="Expensive Mountain", estimated_transport_paise=500000, tags=["mountain"]),
            _make_candidate(id=3, name="Nature Waterfall", estimated_transport_paise=50000, tags=["nature", "waterfall"]),
        ]
        results = recommend_destinations(
            candidates=candidates,
            budget_per_person_paise=500000,
            user_interests=["nature", "waterfall"],
            travel_month=11,
            duration_days=3,
            traveler_count=2,
        )
        assert len(results) > 0
        # Nature Waterfall should rank highly due to interest match
        names = [r.candidate.name for r in results]
        assert "Nature Waterfall" in names

    def test_closed_destination_rejected(self):
        candidates = [
            _make_candidate(id=1, accessibility_status="closed"),
        ]
        results = recommend_destinations(
            candidates=candidates,
            budget_per_person_paise=500000,
            user_interests=["nature"],
            travel_month=1,
            duration_days=3,
        )
        assert len(results) == 0  # Closed destinations are filtered out

    def test_budget_warning(self):
        candidates = [
            _make_candidate(id=1, estimated_transport_paise=500000, estimated_accommodation_paise=300000),
        ]
        results = recommend_destinations(
            candidates=candidates,
            budget_per_person_paise=200000,  # Very low budget
            user_interests=["nature"],
            travel_month=11,
            duration_days=5,
        )
        assert len(results) > 0
        assert any("exceed" in w.lower() or "budget" in w.lower() for w in results[0].warnings)

    def test_max_results_limit(self):
        candidates = [_make_candidate(id=i, name=f"Dest {i}") for i in range(10)]
        results = recommend_destinations(
            candidates=candidates,
            budget_per_person_paise=500000,
            user_interests=["nature"],
            travel_month=11,
            duration_days=3,
            max_results=3,
        )
        assert len(results) <= 3

    def test_match_reason_generated(self):
        candidates = [
            _make_candidate(tags=["nature", "waterfall"]),
        ]
        results = recommend_destinations(
            candidates=candidates,
            budget_per_person_paise=1000000,
            user_interests=["nature"],
            travel_month=11,
            duration_days=3,
        )
        assert results[0].match_reason
        assert "Recommended" in results[0].match_reason
