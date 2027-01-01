"""TripWise AI — Authentication, Refresh Rotation, Authorization & Account Tests."""

from httpx import AsyncClient


async def test_register_login_me_update_delete(client: AsyncClient):
    reg = await client.post("/v1/auth/register", json={
        "email": "traveler1@example.com",
        "password": "StrongPassword!123",
        "display_name": "Aarav",
    })
    assert reg.status_code == 201
    tokens = reg.json()
    assert tokens["access_token"]
    assert tokens["refresh_token"]
    assert tokens["display_name"] == "Aarav"

    # Duplicate register fails with 409
    dup = await client.post("/v1/auth/register", json={
        "email": "traveler1@example.com",
        "password": "StrongPassword!123",
        "display_name": "Aarav",
    })
    assert dup.status_code == 409

    # Bad login fails with 401
    bad_login = await client.post("/v1/auth/login", json={
        "email": "traveler1@example.com",
        "password": "WrongPassword",
    })
    assert bad_login.status_code == 401

    # Valid login
    login = await client.post("/v1/auth/login", json={
        "email": "traveler1@example.com",
        "password": "StrongPassword!123",
    })
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # Profile read & update
    me = await client.get("/v1/users/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "traveler1@example.com"

    upd = await client.patch("/v1/users/me", headers=headers, json={
        "home_city": "Bengaluru",
        "preferred_pace": "relaxed",
        "preferred_interests": ["nature", "waterfall"],
    })
    assert upd.status_code == 200
    assert upd.json()["home_city"] == "Bengaluru"
    assert upd.json()["preferred_pace"] == "relaxed"

    # Delete account
    deleted = await client.delete("/v1/users/me", headers=headers)
    assert deleted.status_code == 204
    after = await client.get("/v1/users/me", headers=headers)
    assert after.status_code == 401


async def test_refresh_token_rotation_and_reuse_detection(client: AsyncClient):
    reg = await client.post("/v1/auth/register", json={
        "email": "rotate@example.com",
        "password": "RotatePassword!1",
        "display_name": "Diya",
    })
    rt1 = reg.json()["refresh_token"]

    rot = await client.post("/v1/auth/refresh", json={"refresh_token": rt1})
    assert rot.status_code == 200
    rt2 = rot.json()["refresh_token"]
    assert rt2 != rt1

    # Reusing revoked rt1 must fail and revoke rt2 as well
    reuse = await client.post("/v1/auth/refresh", json={"refresh_token": rt1})
    assert reuse.status_code == 401

    after_reuse = await client.post("/v1/auth/refresh", json={"refresh_token": rt2})
    assert after_reuse.status_code == 401


async def test_private_trip_authorization_isolation(client: AsyncClient):
    u1 = await client.post("/v1/auth/register", json={
        "email": "owner@example.com",
        "password": "PasswordOwner!1",
        "display_name": "Owner",
    })
    u2 = await client.post("/v1/auth/register", json={
        "email": "other@example.com",
        "password": "PasswordOther!1",
        "display_name": "Other",
    })
    h1 = {"Authorization": f"Bearer {u1.json()['access_token']}"}
    h2 = {"Authorization": f"Bearer {u2.json()['access_token']}"}

    created = await client.post("/v1/trips", headers=h1, json={
        "title": "Owner Secret Trip",
        "origin_name": "New Delhi",
        "destination_id": 1,
        "duration_days": 3,
        "traveler_count": 2,
        "budget_amount_paise": 2000000,
        "budget_basis": "per_person",
    })
    assert created.status_code == 201
    trip_id = created.json()["id"]

    # Another user cannot read, modify, or delete it
    assert (await client.get(f"/v1/trips/{trip_id}", headers=h2)).status_code == 403
    assert (await client.patch(f"/v1/trips/{trip_id}", headers=h2, json={"title": "Hacked"})).status_code == 403
    assert (await client.delete(f"/v1/trips/{trip_id}", headers=h2)).status_code == 403

    # Anonymous user cannot read it either
    assert (await client.get(f"/v1/trips/{trip_id}")).status_code == 403

    # Sharing generates a token allowing read-only access via /shared/{token}
    share = await client.post(f"/v1/trips/{trip_id}/share", headers=h1)
    assert share.status_code == 200
    token = share.json()["share_token"]
    shared_get = await client.get(f"/v1/trips/shared/{token}")
    assert shared_get.status_code == 200
    assert shared_get.json()["title"] == "Owner Secret Trip"


async def test_google_sign_in_unconfigured_returns_503(client: AsyncClient):
    resp = await client.post("/v1/auth/google", json={"id_token": "dummy-google-token-value"})
    assert resp.status_code == 503
