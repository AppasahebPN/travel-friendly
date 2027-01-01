"""TripWise AI — Deterministic Budget Calculation Engine.

All monetary values are in **paise** (1/100 INR) internally.
This module NEVER uses an LLM for arithmetic.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class CostItem:
    """A single cost line-item with explicit basis and sharing semantics."""
    category: str        # e.g. "transport", "accommodation", "food"
    label: str           # Human-readable description
    amount_paise: int    # Cost in paise
    cost_basis: str      # per_person | per_room_per_night | per_vehicle_per_day | per_group | per_journey | per_activity
    quantity: int = 1    # e.g. number of nights, number of journeys
    is_shared: bool = False   # True = split among travelers
    is_estimated: bool = True
    source: Optional[str] = None
    notes: Optional[str] = None


@dataclass
class BudgetResult:
    """Result of a complete budget calculation."""
    line_items: List[CostItem] = field(default_factory=list)
    total_cost_paise: int = 0
    per_person_cost_paise: int = 0
    budget_limit_paise: int = 0
    remaining_paise: int = 0
    is_over_budget: bool = False
    traveler_count: int = 1
    missing_costs: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


def _paise(inr: float) -> int:
    """Convert INR float to paise int, rounding to nearest paise."""
    return round(inr * 100)


def _inr(paise: int) -> float:
    """Convert paise to INR float."""
    return paise / 100


def calculate_per_person_share(
    amount_paise: int,
    cost_basis: str,
    traveler_count: int,
    is_shared: bool,
    quantity: int = 1,
) -> int:
    """Calculate what one person pays for this line item.

    Rules:
    - per_person: each person pays full amount × quantity.
    - per_room_per_night: shared cost split among travelers × quantity.
    - per_vehicle_per_day: shared cost split among travelers × quantity.
    - per_group: shared cost split among travelers × quantity.
    - per_journey: if shared, split; otherwise per-person × quantity.
    - per_activity: per-person × quantity.
    """
    total = amount_paise * quantity

    if cost_basis == "per_person" or cost_basis == "per_activity":
        return total  # each person pays this

    if is_shared and traveler_count > 1:
        # Ceiling division to ensure costs are fully covered
        return math.ceil(total / traveler_count)

    return total


def compute_total_group_cost(
    line_items: List[CostItem],
    traveler_count: int,
) -> int:
    """Compute total group cost from all line items.

    Individual (per-person) items are multiplied by traveler count.
    Shared items are counted once.
    """
    total = 0
    for item in line_items:
        item_total = item.amount_paise * item.quantity

        if item.cost_basis in ("per_person", "per_activity"):
            total += item_total * traveler_count
        else:
            # Shared costs counted once regardless of travelers
            total += item_total

    return total


def compute_per_person_cost(
    line_items: List[CostItem],
    traveler_count: int,
) -> int:
    """Compute per-person cost from all line items."""
    total = 0
    for item in line_items:
        share = calculate_per_person_share(
            amount_paise=item.amount_paise,
            cost_basis=item.cost_basis,
            traveler_count=traveler_count,
            is_shared=item.is_shared,
            quantity=item.quantity,
        )
        total += share
    return total


def calculate_budget(
    line_items: List[CostItem],
    budget_amount_paise: int,
    budget_basis: str,
    traveler_count: int,
) -> BudgetResult:
    """Master budget calculation.

    Args:
        line_items: All cost items for the trip.
        budget_amount_paise: User's stated budget in paise.
        budget_basis: "per_person" or "total_group".
        traveler_count: Number of travelers.

    Returns:
        BudgetResult with totals, per-person, remaining, and warnings.
    """
    if traveler_count < 1:
        traveler_count = 1

    missing_costs: List[str] = []
    warnings: List[str] = []

    # Detect items with zero cost that probably shouldn't be zero
    for item in line_items:
        if item.amount_paise == 0 and not item.notes:
            missing_costs.append(f"{item.category}: {item.label}")

    total_group = compute_total_group_cost(line_items, traveler_count)
    per_person = compute_per_person_cost(line_items, traveler_count)

    # Normalize budget to per-person for comparison
    if budget_basis == "total_group":
        budget_per_person = math.ceil(budget_amount_paise / traveler_count)
        budget_total = budget_amount_paise
    else:  # per_person
        budget_per_person = budget_amount_paise
        budget_total = budget_amount_paise * traveler_count

    remaining = budget_per_person - per_person
    is_over = remaining < 0

    if is_over:
        overspend_inr = _inr(abs(remaining))
        warnings.append(
            f"Trip exceeds budget by ₹{overspend_inr:,.0f} per person."
        )

    if missing_costs:
        warnings.append(
            f"{len(missing_costs)} cost(s) could not be estimated and are shown as ₹0. "
            "The actual trip cost may be higher."
        )

    return BudgetResult(
        line_items=line_items,
        total_cost_paise=total_group,
        per_person_cost_paise=per_person,
        budget_limit_paise=budget_per_person,
        remaining_paise=remaining,
        is_over_budget=is_over,
        traveler_count=traveler_count,
        missing_costs=missing_costs,
        warnings=warnings,
    )


# ── Convenience builders ─────────────────────────────────────────────

def build_transport_cost(
    label: str,
    amount_paise: int,
    transport_type: str = "train",
    is_shared: bool = False,
    source: Optional[str] = None,
) -> CostItem:
    """Create a transport cost item."""
    basis = "per_person"
    if transport_type in ("car", "scooter", "taxi", "auto"):
        basis = "per_vehicle_per_day" if transport_type == "scooter" else "per_journey"
        is_shared = True
    return CostItem(
        category="transport",
        label=label,
        amount_paise=amount_paise,
        cost_basis=basis,
        is_shared=is_shared,
        source=source,
    )


def build_accommodation_cost(
    label: str,
    price_per_night_paise: int,
    nights: int,
    is_shared: bool = True,
    source: Optional[str] = None,
) -> CostItem:
    """Create an accommodation cost item."""
    return CostItem(
        category="accommodation",
        label=label,
        amount_paise=price_per_night_paise,
        cost_basis="per_room_per_night",
        quantity=nights,
        is_shared=is_shared,
        source=source,
    )


def build_food_cost(
    daily_estimate_paise: int,
    days: int,
    source: Optional[str] = None,
) -> CostItem:
    """Create a food cost item (always per-person)."""
    return CostItem(
        category="food",
        label=f"Food ({days} days)",
        amount_paise=daily_estimate_paise,
        cost_basis="per_person",
        quantity=days,
        source=source,
        notes="Estimated daily food budget",
    )


def build_entry_fee(
    label: str,
    amount_paise: int,
    source: Optional[str] = None,
    is_estimated: bool = True,
) -> CostItem:
    """Create an entry fee cost item (per-person)."""
    return CostItem(
        category="entry_fees",
        label=label,
        amount_paise=amount_paise,
        cost_basis="per_person",
        is_estimated=is_estimated,
        source=source,
    )


def build_fuel_cost(
    distance_km: float,
    mileage_kmpl: float = 40.0,
    fuel_price_paise_per_liter: int = 10500,  # ₹105/L default
    source: Optional[str] = None,
) -> CostItem:
    """Estimate fuel cost from distance and mileage."""
    if mileage_kmpl <= 0:
        mileage_kmpl = 40.0
    liters = distance_km / mileage_kmpl
    total_paise = round(liters * fuel_price_paise_per_liter)
    return CostItem(
        category="fuel",
        label=f"Fuel ({distance_km:.0f} km @ {mileage_kmpl:.0f} km/L)",
        amount_paise=total_paise,
        cost_basis="per_group",
        is_shared=True,
        source=source,
        notes=f"Fuel price: ₹{fuel_price_paise_per_liter / 100:.0f}/L, Mileage: {mileage_kmpl:.0f} km/L",
    )


def build_scooter_rental(
    daily_rate_paise: int,
    days: int,
    source: Optional[str] = None,
) -> CostItem:
    """Create scooter rental cost (shared among riders)."""
    return CostItem(
        category="local_transport",
        label=f"Scooter rental ({days} days @ ₹{daily_rate_paise / 100:.0f}/day)",
        amount_paise=daily_rate_paise,
        cost_basis="per_vehicle_per_day",
        quantity=days,
        is_shared=True,
        source=source,
    )


def build_contingency(
    subtotal_paise: int,
    percentage: float = 0.10,
) -> CostItem:
    """Add a contingency buffer as a percentage of subtotal."""
    amount = round(subtotal_paise * percentage)
    return CostItem(
        category="contingency",
        label=f"Contingency ({percentage * 100:.0f}%)",
        amount_paise=amount,
        cost_basis="per_person",
        is_estimated=True,
        notes="Buffer for unexpected expenses",
    )


def build_local_transport(
    daily_estimate_paise: int,
    days: int,
    source: Optional[str] = None,
) -> CostItem:
    """Daily local transport estimate."""
    return CostItem(
        category="local_transport",
        label=f"Local transport ({days} days)",
        amount_paise=daily_estimate_paise,
        cost_basis="per_person",
        quantity=days,
        source=source,
        notes="Estimated daily local transport",
    )


def estimate_trip_costs(
    destination_data: dict,
    traveler_count: int,
    duration_days: int,
    transport_type: str = "train",
    accommodation_pref: str = "budget",
) -> List[CostItem]:
    """Build a full cost estimate from destination data.

    Args:
        destination_data: Dict containing transport, accommodation, attraction data.
        traveler_count: Number of travelers.
        duration_days: Trip duration in days.
        transport_type: Primary transport mode.
        accommodation_pref: budget | mid_range | any.

    Returns:
        List of CostItems representing all estimated trip costs.
    """
    items: List[CostItem] = []
    nights = max(duration_days - 1, 1)

    # Outbound transport
    outbound_price = destination_data.get("outbound_transport_paise", 0)
    items.append(build_transport_cost(
        label=f"Outbound ({transport_type})",
        amount_paise=outbound_price,
        transport_type=transport_type,
        source=destination_data.get("transport_source"),
    ))

    # Return transport
    return_price = destination_data.get("return_transport_paise", outbound_price)
    items.append(build_transport_cost(
        label=f"Return ({transport_type})",
        amount_paise=return_price,
        transport_type=transport_type,
        source=destination_data.get("transport_source"),
    ))

    # Accommodation
    accom_price = destination_data.get("accommodation_per_night_paise", 0)
    items.append(build_accommodation_cost(
        label=f"Stay ({nights} nights)",
        price_per_night_paise=accom_price,
        nights=nights,
        source=destination_data.get("accommodation_source"),
    ))

    # Food
    food_daily = destination_data.get("food_per_day_paise", 50000)  # ₹500 default
    items.append(build_food_cost(
        daily_estimate_paise=food_daily,
        days=duration_days,
    ))

    # Local transport
    local_daily = destination_data.get("local_transport_per_day_paise", 20000)  # ₹200 default
    items.append(build_local_transport(
        daily_estimate_paise=local_daily,
        days=duration_days,
    ))

    # Entry fees
    total_entry = destination_data.get("total_entry_fees_paise", 0)
    if total_entry > 0:
        items.append(build_entry_fee(
            label="Entry fees (all attractions)",
            amount_paise=total_entry,
            source=destination_data.get("fees_source"),
        ))

    # Contingency
    subtotal = compute_per_person_cost(items, traveler_count)
    items.append(build_contingency(subtotal, 0.10))

    return items


# ── Phase 5: Budget Optimizer, Actual vs Estimated, Alerts & Split ────

@dataclass
class BudgetOptimizationOption:
    strategy: str
    description: str
    estimated_saving_paise: int
    per_person_saving_paise: int
    preserves_important_activities: bool = True
    category: str = "general"


def evaluate_budget_alerts(result: BudgetResult) -> List[str]:
    """Generate clear threshold alerts based on deterministic paise totals."""
    alerts: List[str] = []
    if result.budget_limit_paise <= 0:
        return alerts
    utilization = result.per_person_cost_paise / result.budget_limit_paise
    if utilization > 1.0:
        alerts.append(
            f"OVER_BUDGET: Exceeds budget by ₹{(result.per_person_cost_paise - result.budget_limit_paise) / 100:,.0f} per person."
        )
    elif utilization >= 0.90:
        alerts.append(
            f"NEAR_LIMIT: Using {utilization * 100:.0f}% of per-person budget limit."
        )
    if result.missing_costs:
        alerts.append(
            f"MISSING_COSTS: {len(result.missing_costs)} item(s) have ₹0 estimate; verify locally."
        )
    return alerts


def optimize_budget(
    line_items: List[CostItem],
    budget_amount_paise: int,
    budget_basis: str,
    traveler_count: int,
    alternative_transport_paise: Optional[int] = None,
    alternative_stay_paise: Optional[int] = None,
    nights: int = 2,
    important_labels: Optional[List[str]] = None,
) -> dict:
    """Identify deterministic cost savings without removing user-marked important activities."""
    traveler_count = max(1, traveler_count)
    protected = {lbl.strip().lower() for lbl in (important_labels or [])}
    current = calculate_budget(line_items, budget_amount_paise, budget_basis, traveler_count)
    options: List[BudgetOptimizationOption] = []

    # 1. Cheaper transport alternative (round-trip)
    transport_items = [i for i in line_items if i.category == "transport"]
    if alternative_transport_paise is not None and transport_items:
        current_transport_pp = compute_per_person_cost(transport_items, traveler_count)
        alt_total_pp = alternative_transport_paise * 2
        if alt_total_pp < current_transport_pp:
            saving_pp = current_transport_pp - alt_total_pp
            options.append(
                BudgetOptimizationOption(
                    strategy="switch_transport",
                    description="Switch to lower-cost intercity transport (e.g., sleeper train/state bus) round-trip.",
                    estimated_saving_paise=saving_pp * traveler_count,
                    per_person_saving_paise=saving_pp,
                    preserves_important_activities=True,
                    category="transport",
                )
            )

    # 2. Cheaper accommodation alternative
    stay_items = [i for i in line_items if i.category == "accommodation"]
    if alternative_stay_paise is not None and stay_items:
        current_stay_pp = compute_per_person_cost(stay_items, traveler_count)
        alt_stay_pp = math.ceil((alternative_stay_paise * max(1, nights)) / traveler_count)
        if alt_stay_pp < current_stay_pp:
            saving_pp = current_stay_pp - alt_stay_pp
            options.append(
                BudgetOptimizationOption(
                    strategy="switch_accommodation",
                    description="Move to a verified hostel dorm or lower-cost shared homestay.",
                    estimated_saving_paise=saving_pp * traveler_count,
                    per_person_saving_paise=saving_pp,
                    preserves_important_activities=True,
                    category="accommodation",
                )
            )

    # 3. Trim optional paid non-important entry/activity items
    optional_paid = [
        i for i in line_items
        if i.category == "entry_fees"
        and i.amount_paise > 0
        and i.label.strip().lower() not in protected
    ]
    if optional_paid and current.is_over_budget:
        opt_pp = compute_per_person_cost(optional_paid, traveler_count)
        options.append(
            BudgetOptimizationOption(
                strategy="review_optional_paid_stops",
                description="Review non-important paid activities while keeping all starred/important stops intact.",
                estimated_saving_paise=opt_pp * traveler_count,
                per_person_saving_paise=opt_pp,
                preserves_important_activities=True,
                category="entry_fees",
            )
        )

    # 4. Shared local transport heuristic for 2+ travelers
    local_items = [i for i in line_items if i.category == "local_transport" and not i.is_shared]
    if local_items and traveler_count >= 2:
        local_pp = compute_per_person_cost(local_items, traveler_count)
        saving_pp = round(local_pp * 0.30)
        if saving_pp > 0:
            options.append(
                BudgetOptimizationOption(
                    strategy="share_local_transport",
                    description="Split a scooter/cab instead of separate individual local transit rides.",
                    estimated_saving_paise=saving_pp * traveler_count,
                    per_person_saving_paise=saving_pp,
                    preserves_important_activities=True,
                    category="local_transport",
                )
            )

    # 5. Contingency reduction note if still slightly over budget
    total_possible_pp = sum(o.per_person_saving_paise for o in options)
    projected_pp = max(0, current.per_person_cost_paise - total_possible_pp)

    return {
        "current_per_person_paise": current.per_person_cost_paise,
        "current_total_paise": current.total_cost_paise,
        "budget_limit_per_person_paise": current.budget_limit_paise,
        "is_currently_over_budget": current.is_over_budget,
        "potential_saving_per_person_paise": total_possible_pp,
        "projected_per_person_paise": projected_pp,
        "alerts": evaluate_budget_alerts(current),
        "protected_labels": sorted(protected),
        "options": [
            {
                "strategy": o.strategy,
                "description": o.description,
                "estimated_saving_paise": o.estimated_saving_paise,
                "per_person_saving_paise": o.per_person_saving_paise,
                "preserves_important_activities": o.preserves_important_activities,
                "category": o.category,
            }
            for o in options
        ],
    }


def compare_actual_vs_estimated(
    estimated_total_paise: int,
    expenses: List[dict],
    traveler_count: int = 1,
) -> dict:
    """Compare recorded actual expenses (integer paise) against deterministic estimate."""
    traveler_count = max(1, traveler_count)
    actual_total = sum(int(e.get("amount_paise", 0)) for e in expenses)
    by_category: dict[str, int] = {}
    for e in expenses:
        cat = str(e.get("category", "other"))
        by_category[cat] = by_category.get(cat, 0) + int(e.get("amount_paise", 0))

    variance = estimated_total_paise - actual_total  # positive = under estimate
    return {
        "estimated_total_paise": estimated_total_paise,
        "actual_total_paise": actual_total,
        "variance_paise": variance,
        "is_over_estimate": variance < 0,
        "estimated_per_person_paise": math.ceil(estimated_total_paise / traveler_count),
        "actual_per_person_paise": math.ceil(actual_total / traveler_count),
        "by_category_paise": by_category,
    }


def compute_group_settlement(expenses: List[dict]) -> dict:
    """Compute who paid what and fair per-person balances in integer paise."""
    paid_totals: dict[str, int] = {}
    owed_totals: dict[str, int] = {}
    total_spend = 0

    for e in expenses:
        amount = int(e.get("amount_paise", 0))
        payer = str(e.get("paid_by", "Self")).strip() or "Self"
        split_n = max(1, int(e.get("split_among_count", 1) or 1))
        total_spend += amount
        paid_totals[payer] = paid_totals.get(payer, 0) + amount
        share = math.ceil(amount / split_n) if e.get("is_shared", True) else amount
        owed_totals[payer] = owed_totals.get(payer, 0) + share

    balances = {
        person: paid_totals.get(person, 0) - owed_totals.get(person, 0)
        for person in sorted(set(paid_totals) | set(owed_totals))
    }
    return {
        "total_group_spend_paise": total_spend,
        "paid_by_person_paise": paid_totals,
        "balances_paise": balances,
    }
