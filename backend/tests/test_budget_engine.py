"""TripWise AI — Budget Engine Unit Tests.

Covers the 10 required scenarios plus additional edge cases.
"""

import pytest
from app.budgeting.engine import (
    CostItem,
    BudgetResult,
    calculate_per_person_share,
    compute_total_group_cost,
    compute_per_person_cost,
    calculate_budget,
    build_transport_cost,
    build_accommodation_cost,
    build_food_cost,
    build_entry_fee,
    build_fuel_cost,
    build_scooter_rental,
    build_contingency,
    build_local_transport,
    estimate_trip_costs,
)


class TestPerPersonShare:
    """Test the per-person share calculation logic."""

    def test_per_person_basis(self):
        """Per-person items: each person pays full amount."""
        share = calculate_per_person_share(
            amount_paise=50000, cost_basis="per_person",
            traveler_count=3, is_shared=False, quantity=1,
        )
        assert share == 50000

    def test_shared_room(self):
        """Two travelers sharing a hotel room split the cost."""
        share = calculate_per_person_share(
            amount_paise=100000, cost_basis="per_room_per_night",
            traveler_count=2, is_shared=True, quantity=3,  # 3 nights
        )
        # 100000 * 3 = 300000 / 2 = 150000
        assert share == 150000

    def test_shared_vehicle(self):
        """Four travelers sharing a rental vehicle."""
        share = calculate_per_person_share(
            amount_paise=50000, cost_basis="per_vehicle_per_day",
            traveler_count=4, is_shared=True, quantity=2,  # 2 days
        )
        # 50000 * 2 = 100000 / 4 = 25000
        assert share == 25000

    def test_single_traveler_no_split(self):
        """Single traveler pays full amount."""
        share = calculate_per_person_share(
            amount_paise=100000, cost_basis="per_room_per_night",
            traveler_count=1, is_shared=True, quantity=1,
        )
        assert share == 100000

    def test_ceiling_division(self):
        """Odd amounts round up (ceiling) so costs are fully covered."""
        share = calculate_per_person_share(
            amount_paise=100001, cost_basis="per_group",
            traveler_count=3, is_shared=True, quantity=1,
        )
        # ceil(100001 / 3) = 33334
        assert share == 33334


class TestTwoTravelersSharing:
    """Scenario 1: Two travelers sharing a hotel room."""

    def test_shared_hotel_room(self):
        items = [
            build_transport_cost("Train", 80000, "train"),
            build_accommodation_cost("Hotel", 100000, nights=4, is_shared=True),
            build_food_cost(50000, days=5),
        ]
        result = calculate_budget(
            line_items=items,
            budget_amount_paise=1500000,  # ₹15,000 per person
            budget_basis="per_person",
            traveler_count=2,
        )
        # Transport: 80000 per person
        # Accommodation: 100000 * 4 / 2 = 200000 per person
        # Food: 50000 * 5 = 250000 per person
        pp = result.per_person_cost_paise
        assert pp == 80000 + 200000 + 250000  # 530000 = ₹5,300


class TestFourTravelersSharing:
    """Scenario 2: Four friends sharing scooter rental."""

    def test_scooter_split(self):
        scooter = build_scooter_rental(daily_rate_paise=40000, days=3)
        items = [scooter]
        result = calculate_budget(
            line_items=items,
            budget_amount_paise=500000,
            budget_basis="per_person",
            traveler_count=4,
        )
        # Scooter: 40000 * 3 = 120000 / 4 = 30000 per person
        assert result.per_person_cost_paise == 30000


class TestPerPersonVsGroupBudget:
    """Scenario 3: Per-person budget vs total-group budget."""

    def test_per_person_budget(self):
        items = [build_food_cost(50000, days=3)]
        result = calculate_budget(
            line_items=items,
            budget_amount_paise=500000,  # ₹5,000 per person
            budget_basis="per_person",
            traveler_count=2,
        )
        assert result.budget_limit_paise == 500000
        assert result.per_person_cost_paise == 150000  # 50000 * 3

    def test_total_group_budget(self):
        items = [build_food_cost(50000, days=3)]
        result = calculate_budget(
            line_items=items,
            budget_amount_paise=1000000,  # ₹10,000 total for group
            budget_basis="total_group",
            traveler_count=2,
        )
        # Budget per person = ceil(1000000 / 2) = 500000
        assert result.budget_limit_paise == 500000
        assert result.per_person_cost_paise == 150000


class TestReturnTransport:
    """Scenario 4: Return transport is counted."""

    def test_round_trip(self):
        items = [
            build_transport_cost("Outbound train", 80000, "train"),
            build_transport_cost("Return train", 80000, "train"),
        ]
        result = calculate_budget(
            line_items=items,
            budget_amount_paise=200000,
            budget_basis="per_person",
            traveler_count=1,
        )
        assert result.per_person_cost_paise == 160000


class TestMultipleNights:
    """Scenario 5: Multiple accommodation nights."""

    def test_four_nights(self):
        items = [build_accommodation_cost("Hotel", 80000, nights=4)]
        result = calculate_budget(
            line_items=items,
            budget_amount_paise=500000,
            budget_basis="per_person",
            traveler_count=1,
        )
        assert result.per_person_cost_paise == 320000  # 80000 * 4


class TestMissingFees:
    """Scenario 6: Missing fees flagged, not silently zero."""

    def test_zero_cost_flagged(self):
        items = [
            CostItem(category="entry_fees", label="Museum entry",
                     amount_paise=0, cost_basis="per_person"),
        ]
        result = calculate_budget(
            line_items=items,
            budget_amount_paise=100000,
            budget_basis="per_person",
            traveler_count=1,
        )
        assert len(result.missing_costs) == 1
        assert "Museum entry" in result.missing_costs[0]
        assert any("could not be estimated" in w for w in result.warnings)


class TestPriceExpiration:
    """Scenario 7: Price expiration (structural check — actual expiry
    is enforced by the service layer, not the budget engine)."""

    def test_expired_price_treated_as_estimate(self):
        items = [
            CostItem(
                category="transport", label="Train",
                amount_paise=80000, cost_basis="per_person",
                is_estimated=True,
                notes="Price from 2024-01, may be outdated",
            ),
        ]
        result = calculate_budget(
            line_items=items, budget_amount_paise=100000,
            budget_basis="per_person", traveler_count=1,
        )
        assert result.per_person_cost_paise == 80000


class TestCurrencyRounding:
    """Scenario 8: Currency and rounding consistency."""

    def test_odd_split_rounds_up(self):
        items = [
            CostItem(category="transport", label="Taxi",
                     amount_paise=99999, cost_basis="per_group",
                     is_shared=True),
        ]
        result = calculate_budget(
            line_items=items, budget_amount_paise=100000,
            budget_basis="per_person", traveler_count=3,
        )
        # ceil(99999 / 3) = 33333
        assert result.per_person_cost_paise == 33333


class TestOverBudget:
    """Scenario 9: Trip exceeding budget."""

    def test_over_budget_flagged(self):
        items = [
            build_transport_cost("Flight", 500000, "flight"),
            build_transport_cost("Return flight", 500000, "flight"),
            build_accommodation_cost("Hotel", 200000, nights=4),
            build_food_cost(80000, days=5),
        ]
        result = calculate_budget(
            line_items=items,
            budget_amount_paise=500000,  # ₹5,000 budget
            budget_basis="per_person",
            traveler_count=1,
        )
        assert result.is_over_budget is True
        assert result.remaining_paise < 0
        assert any("exceeds budget" in w for w in result.warnings)


class TestZeroRemaining:
    """Scenario 10: Exactly zero remaining budget."""

    def test_exact_budget(self):
        items = [
            CostItem(category="transport", label="Bus",
                     amount_paise=100000, cost_basis="per_person"),
        ]
        result = calculate_budget(
            line_items=items, budget_amount_paise=100000,
            budget_basis="per_person", traveler_count=1,
        )
        assert result.remaining_paise == 0
        assert result.is_over_budget is False


class TestFuelEstimation:
    """Test fuel cost builder."""

    def test_fuel_cost(self):
        fuel = build_fuel_cost(
            distance_km=200,
            mileage_kmpl=40,
            fuel_price_paise_per_liter=10500,
        )
        # 200 / 40 = 5 liters * 10500 = 52500 paise = ₹525
        assert fuel.amount_paise == 52500
        assert fuel.is_shared is True
        assert "200 km" in fuel.label


class TestEstimateTripCosts:
    """Test the estimate_trip_costs helper."""

    def test_basic_trip_estimate(self):
        dest_data = {
            "outbound_transport_paise": 80000,
            "return_transport_paise": 80000,
            "accommodation_per_night_paise": 100000,
            "food_per_day_paise": 50000,
            "local_transport_per_day_paise": 20000,
            "total_entry_fees_paise": 15000,
        }
        items = estimate_trip_costs(dest_data, traveler_count=2, duration_days=3)
        assert len(items) >= 6  # transport x2, accom, food, local, entry, contingency
        categories = [i.category for i in items]
        assert "transport" in categories
        assert "accommodation" in categories
        assert "food" in categories
        assert "contingency" in categories


class TestGroupCostComputation:
    """Test total group cost vs per-person cost."""

    def test_group_total(self):
        items = [
            CostItem(category="transport", label="Train", amount_paise=80000,
                     cost_basis="per_person"),
            CostItem(category="accommodation", label="Hotel", amount_paise=100000,
                     cost_basis="per_room_per_night", is_shared=True, quantity=2),
        ]
        group_total = compute_total_group_cost(items, traveler_count=2)
        # Train: 80000 * 2 = 160000
        # Hotel: 100000 * 2 = 200000 (shared, counted once)
        assert group_total == 360000

        per_person = compute_per_person_cost(items, traveler_count=2)
        # Train: 80000
        # Hotel: ceil(200000 / 2) = 100000
        assert per_person == 180000
