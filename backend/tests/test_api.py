"""TripWise AI — API endpoint integration tests (DB-backed)."""

from httpx import AsyncClient


async def test_root(client: AsyncClient):
    resp = await client.get("/")
    assert resp.status_code == 200
    assert resp.json()["app"] == "TripWise AI"


async def test_health(client: AsyncClient):
    resp = await client.get("/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] in ("ok", "degraded")
    assert "version" in data
    assert "database" in data


async def test_list_destinations(client: AsyncClient):
    resp = await client.get("/v1/destinations")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) >= 50
    assert "name" in data[0]
    assert "slug" in data[0]


async def test_list_destinations_filter_hidden_gems(client: AsyncClient):
    resp = await client.get("/v1/destinations", params={"is_hidden_gem": True})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) > 0
    for d in data:
        assert d["is_hidden_gem"] is True


async def test_get_destination_detail(client: AsyncClient):
    resp = await client.get("/v1/destinations/1")
    assert resp.status_code == 200
    data = resp.json()
    assert "attractions" in data
    assert "accommodations" in data
    assert "seasonal_conditions" in data
    assert len(data["attractions"]) > 0


async def test_get_destination_not_found(client: AsyncClient):
    resp = await client.get("/v1/destinations/9999")
    assert resp.status_code == 404


async def test_trip_preview(client: AsyncClient):
    resp = await client.post("/v1/trips/preview", json={
        "origin_city": "Bangalore",
        "budget_amount": 10000,
        "budget_basis": "per_person",
        "traveler_count": 2,
        "duration_days": 3,
        "interests": ["nature", "waterfall"],
        "transport_preferences": ["train", "bus"],
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "recommendations" in data
    assert len(data["recommendations"]) > 0
    assert data["demo_mode"] is False

    rec = data["recommendations"][0]
    assert "destination" in rec
    assert "estimated_cost_per_person_paise" in rec
    assert rec["match_reason"]


async def test_trip_preview_total_group_budget(client: AsyncClient):
    resp = await client.post("/v1/trips/preview", json={
        "origin_city": "Delhi",
        "budget_amount": 30000,
        "budget_basis": "total_group",
        "traveler_count": 3,
        "duration_days": 5,
        "interests": ["nature"],
    })
    assert resp.status_code == 200
    assert resp.json()["recommendations"]


async def test_budget_breakdown(client: AsyncClient):
    resp = await client.post("/v1/trips/1/budget", json={
        "origin_city": "Bangalore",
        "budget_amount": 15000,
        "budget_basis": "per_person",
        "traveler_count": 2,
        "duration_days": 5,
        "interests": ["nature"],
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "line_items" in data
    assert "total_cost_paise" in data
    assert "per_person_cost_paise" in data
    assert "remaining_paise" in data
    assert data["traveler_count"] == 2
    assert data["demo_mode"] is False


async def test_transport_options(client: AsyncClient):
    resp = await client.get("/v1/destinations/1/transport", params={"origin_city": "Delhi"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) > 0
    assert "transport_type" in data[0]
    assert "estimated_price_paise" in data[0]


async def test_feedback(client: AsyncClient):
    resp = await client.post("/v1/feedback", json={
        "rating": 5,
        "feedback_reason": "Great recommendations!",
        "actual_cost": 11500.0,
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "received"
    assert isinstance(data["id"], int)


async def test_booking_click(client: AsyncClient):
    resp = await client.post("/v1/booking-clicks", json={
        "provider": "IRCTC Official Portal",
        "destination_url": "https://www.irctc.co.in/",
        "destination_id": 1,
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "recorded"
    assert isinstance(data["id"], int)
    assert "affiliate_disclosure" in data


async def test_invalid_budget_basis(client: AsyncClient):
    resp = await client.post("/v1/trips/preview", json={
        "origin_city": "Delhi",
        "budget_amount": 10000,
        "budget_basis": "invalid_basis",
        "traveler_count": 1,
    })
    assert resp.status_code == 422


async def test_config(client: AsyncClient):
    resp = await client.get("/v1/config")
    assert resp.status_code == 200
    data = resp.json()
    assert data["app_name"] == "TripWise AI"
    assert "New Delhi" in data["default_origin_cities"]
    assert data["currency"] == "INR"


async def test_generate_itinerary(client: AsyncClient):
    resp = await client.post("/v1/trips/generate", json={
        "destination_id": 1,
        "origin_city": "New Delhi",
        "duration_days": 3,
        "traveler_count": 2,
        "budget_amount": 20000,
        "budget_basis": "per_person",
        "pace": "moderate",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["destination_id"] == 1
    assert len(data["days"]) == 3
    assert data["total_spend_paise"] > 0
    assert len(data["days"][0]["activities"]) > 0


async def test_destination_weather(client: AsyncClient):
    resp = await client.get("/v1/destinations/1/weather")
    assert resp.status_code == 200
    data = resp.json()
    assert "temperature_celsius" in data
    assert "condition_description" in data
    assert "source" in data


async def test_destination_sub_endpoints(client: AsyncClient):
    resp_attr = await client.get("/v1/destinations/1/attractions")
    assert resp_attr.status_code == 200
    assert len(resp_attr.json()) > 0

    resp_acc = await client.get("/v1/destinations/1/accommodations")
    assert resp_acc.status_code == 200
    assert len(resp_acc.json()) > 0


async def test_saved_trips_flow(client: AsyncClient):
    client.headers["X-Guest-Key"] = "a" * 64
    save_resp = await client.post("/v1/trips", json={
        "title": "Hampi Heritage Trip",
        "origin_name": "Bengaluru",
        "destination_id": 2,
        "duration_days": 3,
        "traveler_count": 2,
        "budget_amount_paise": 1500000,
        "budget_basis": "per_person",
        "pace": "moderate",
    })
    assert save_resp.status_code == 201
    trip = save_resp.json()
    trip_id = trip["id"]

    path = f"/v1/trips/{trip_id}"
    client.headers.pop("X-Guest-Key")
    assert (await client.get(path)).status_code == 403
    assert (await client.get("/v1/trips")).status_code == 401
    client.headers["X-Guest-Key"] = "b" * 64
    assert (await client.get("/v1/trips")).json() == []
    assert (await client.get(path + "/expenses")).status_code == 403
    assert (await client.delete(path)).status_code == 403
    assert (await client.post("/v1/trips/sync", json={"operations": [
        {"client_trip_id": "other", "operation": "delete", "trip_id": trip_id}
    ]})).status_code == 403
    client.headers["X-Guest-Key"] = "a" * 64
    get_resp = await client.get(path)
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "Hampi Heritage Trip"

    patch_resp = await client.patch(f"/v1/trips/{trip_id}", json={"title": "Hampi Weekend"})
    assert patch_resp.status_code == 200
    assert patch_resp.json()["title"] == "Hampi Weekend"
    assert patch_resp.json()["sync_version"] == 2

    list_resp = await client.get("/v1/trips")
    assert list_resp.status_code == 200
    assert any(t["id"] == trip_id for t in list_resp.json())

    del_resp = await client.delete(f"/v1/trips/{trip_id}")
    assert del_resp.status_code == 204


async def test_ai_assist(client: AsyncClient):
    resp = await client.post("/v1/trips/1/ai-assist", json={
        "origin_city": "New Delhi",
        "duration_days": 3,
        "budget_amount": 15000,
        "budget_basis": "per_person",
        "traveler_count": 1,
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "destination_name" in data
    assert "why_recommended" in data
    assert "cost_saving_tips" in data
    assert "packing_suggestions" in data
    assert len(data["days"]) == 3


async def test_unready_database(client, monkeypatch):
    async def unavailable():
        return False, "unavailable"

    monkeypatch.setattr("app.api.routes.check_database_health", unavailable)
    response = await client.get("/v1/health")
    assert response.status_code == 503
    assert response.json()["status"] == "degraded"


async def test_auth_rate_limit(client):
    for _ in range(10):
        assert (await client.post("/v1/auth/login", json={})).status_code == 422
    assert (await client.post("/v1/auth/login", json={})).status_code == 429
    assert (await client.get("/v1/config")).status_code == 200
