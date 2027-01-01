"""TripWise AI — Tests for 52-destination expansion, engines, expenses, checklists, and sync."""

from httpx import AsyncClient

from app.budgeting.engine import (
    CostItem,
    compare_actual_vs_estimated,
    compute_group_settlement,
    optimize_budget,
)
from app.itinerary.engine import (
    apply_weather_alternatives,
    generate_itinerary,
    optimize_day_route,
    regenerate_itinerary_day,
)
from app.services.seeder import seed_database_session


async def test_seed_covers_all_six_regions_and_is_idempotent(db_session_factory, client: AsyncClient):
    resp = await client.get("/v1/destinations", params={"limit": 200})
    assert resp.status_code == 200
    all_dests = resp.json()
    assert len(all_dests) >= 50
    regions = {d["region"] for d in all_dests}
    for expected in (
        "North India",
        "South India",
        "Northeast India",
        "West India",
        "Central India",
        "East India",
    ):
        assert expected in regions, f"Missing region {expected}"

    # Running seeder a second time inserts 0 duplicates
    async with db_session_factory() as session:
        inserted = await seed_database_session(session)
        assert inserted == 0


async def test_destination_search_filters_nearby_and_compare(client: AsyncClient):
    search = await client.get("/v1/destinations/search", params={"search": "valley", "limit": 5, "offset": 0})
    assert search.status_code == 200
    sdata = search.json()
    assert sdata["total"] > 0
    assert len(sdata["items"]) <= 5

    nearby = await client.get("/v1/destinations/nearby", params={"latitude": 15.335, "longitude": 76.46, "radius_km": 400})
    assert nearby.status_code == 200
    assert len(nearby.json()) > 0
    assert nearby.json()[0]["distance_km"] <= 400

    cmp_resp = await client.get("/v1/destinations/compare", params={"ids": "1,2,3"})
    assert cmp_resp.status_code == 200
    assert cmp_resp.json()["count"] == 3

    map_resp = await client.get("/v1/destinations/1/map")
    assert map_resp.status_code == 200
    assert map_resp.json()["markers"]


def test_budget_optimizer_preserves_important_and_tracks_settlement():
    items = [
        CostItem("transport", "Flight Outbound", 500000, "per_person"),
        CostItem("transport", "Flight Return", 500000, "per_person"),
        CostItem("accommodation", "Hotel", 300000, "per_room_per_night", quantity=2, is_shared=True),
        CostItem("local_transport", "Autos", 50000, "per_person", quantity=2, is_shared=False),
        CostItem("entry_fees", "Living Root Bridge", 5000, "per_person"),
    ]
    opt = optimize_budget(
        line_items=items,
        budget_amount_paise=800000,
        budget_basis="per_person",
        traveler_count=2,
        alternative_transport_paise=150000,
        alternative_stay_paise=100000,
        nights=2,
        important_labels=["Living Root Bridge"],
    )
    assert opt["is_currently_over_budget"] is True
    assert opt["potential_saving_per_person_paise"] > 0
    assert "living root bridge" in opt["protected_labels"]

    cmp_actual = compare_actual_vs_estimated(
        estimated_total_paise=1000000,
        expenses=[{"category": "food", "amount_paise": 250000}],
        traveler_count=2,
    )
    assert cmp_actual["variance_paise"] == 750000
    assert cmp_actual["is_over_estimate"] is False

    settlement = compute_group_settlement([
        {"amount_paise": 200000, "paid_by": "Aarav", "split_among_count": 2, "is_shared": True},
        {"amount_paise": 100000, "paid_by": "Diya", "split_among_count": 2, "is_shared": True},
    ])
    assert settlement["total_group_spend_paise"] == 300000
    assert settlement["balances_paise"]["Aarav"] == 100000


def test_itinerary_regenerate_day_optimize_route_and_weather():
    dest = {
        "id": 1,
        "name": "Test Hill",
        "destination_type": "hill_station",
        "attractions": [
            {"name": "Spot A", "category": "viewpoint", "latitude": 25.0, "longitude": 91.0, "typical_visit_duration_minutes": 60, "fees": []},
            {"name": "Spot B", "category": "waterfall", "latitude": 25.5, "longitude": 91.5, "typical_visit_duration_minutes": 60, "fees": []},
            {"name": "Spot C", "category": "temple", "latitude": 25.01, "longitude": 91.01, "typical_visit_duration_minutes": 60, "fees": []},
        ],
    }
    itin = generate_itinerary(dest, duration_days=2, traveler_count=2, pace="fast")
    orig_day2_title = itin.days[1].title

    updated = regenerate_itinerary_day(dest, itin, day_number=1, pace="relaxed")
    assert updated.days[1].title == orig_day2_title  # Day 2 preserved

    optimized = optimize_day_route(updated, day_number=1, is_mountain=True)
    assert optimized.total_spend_paise >= 0

    apply_weather_alternatives(optimized, precipitation_probability_pct=80)
    assert any("Rain risk" in w for d in optimized.days for w in d.warnings)


async def test_expenses_checklists_and_offline_sync(client: AsyncClient):
    client.headers["X-Guest-Key"] = "a" * 64
    # Batch sync creates trip idempotently
    sync1 = await client.post("/v1/trips/sync", json={
        "operations": [
            {
                "client_trip_id": "offline-uuid-123",
                "operation": "upsert",
                "payload": {
                    "title": "Coorg Coffee Escape",
                    "origin_name": "Bengaluru",
                    "destination_id": 4,
                    "duration_days": 3,
                    "traveler_count": 2,
                    "budget_amount_paise": 1200000,
                    "budget_basis": "per_person",
                },
            }
        ]
    })
    assert sync1.status_code == 200
    trip_id = sync1.json()["results"][0]["trip"]["id"]

    # Repeating same client_trip_id deduplicates to the same server trip id
    sync2 = await client.post("/v1/trips/sync", json={
        "operations": [
            {
                "client_trip_id": "offline-uuid-123",
                "operation": "upsert",
                "payload": {
                    "title": "Coorg Coffee Escape",
                    "origin_name": "Bengaluru",
                    "destination_id": 4,
                    "duration_days": 3,
                    "traveler_count": 2,
                    "budget_amount_paise": 1200000,
                    "budget_basis": "per_person",
                },
            }
        ]
    })
    assert sync2.json()["results"][0]["trip"]["id"] == trip_id

    # A different guest retrying the same client ID must get a separate trip.
    import json
    other = await client.post("/v1/trips/sync", headers={"X-Guest-Key": "b" * 64},
                              json=json.loads(sync2.request.content))
    assert other.status_code == 200
    assert other.json()["results"][0]["trip"]["id"] != trip_id

    # Stale expected_sync_version triggers conflict status
    conflict = await client.post("/v1/trips/sync", json={
        "operations": [
            {
                "client_trip_id": "offline-uuid-123",
                "operation": "upsert",
                "trip_id": trip_id,
                "expected_sync_version": 999,
                "payload": {
                    "title": "Stale Edit",
                    "origin_name": "Bengaluru",
                    "destination_id": 4,
                    "duration_days": 3,
                    "traveler_count": 2,
                    "budget_amount_paise": 1200000,
                    "budget_basis": "per_person",
                },
            }
        ]
    })
    assert conflict.json()["results"][0]["status"] == "conflict"

    # Expense tracker
    exp = await client.post(f"/v1/trips/{trip_id}/expenses", json={
        "category": "food",
        "title": "Estate lunch",
        "amount_paise": 85000,
        "paid_by": "Self",
        "split_among_count": 2,
        "is_shared": True,
    })
    assert exp.status_code == 201
    exp_summary = await client.get(f"/v1/trips/{trip_id}/expenses")
    assert exp_summary.status_code == 200
    assert exp_summary.json()["comparison"]["actual_total_paise"] == 85000

    # Checklist
    chk = await client.post(f"/v1/trips/{trip_id}/checklists", json={
        "title": "Raincoat",
        "checklist_type": "packing",
        "category": "weather",
    })
    assert chk.status_code == 201
    item_id = chk.json()["id"]
    toggled = await client.patch(f"/v1/trips/{trip_id}/checklists/{item_id}", json={"is_checked": True})
    assert toggled.json()["is_checked"] is True
