"""TripWise AI — API v1 Router (Database-Backed Production Implementation).

All endpoints under /v1 persist to and query from PostgreSQL/SQLAlchemy repositories
with guest saves scoped by an installation-specific X-Guest-Key.
"""

from __future__ import annotations

import hashlib
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import check_database_health, get_db
from app.core.security import get_optional_user
from app.models.models import Trip, User
from app.repositories.trip_repository import TripRepository
from app.schemas.schemas import (
    AIQuestionRequest,
    AccommodationOut,
    AttractionOut,
    BookingClickCreate,
    BudgetBreakdown,
    ConfigResponse,
    DestinationBrief,
    DestinationDetail,
    FeedbackCreate,
    GenerateItineraryRequest,
    GeneratedItineraryOut,
    HealthResponse,
    TransportOptionOut,
    TripChecklistCreate,
    TripChecklistOut,
    TripChecklistToggle,
    TripExpenseCreate,
    TripExpenseOut,
    TripOptimizeRouteRequest,
    TripPreferencesRequest,
    TripPreviewResponse,
    TripRegenerateDayRequest,
    TripSaveRequest,
    TripSyncBatchRequest,
    TripUpdateRequest,
    WeatherOut,
)
from app.services.trip_service_db import TripServiceDB, _trip_to_dict

router = APIRouter(prefix="/v1", tags=["v1"])


def guest_identity(x_guest_key: Optional[str] = Header(None, pattern=r"^[a-f0-9]{64}$")) -> Optional[str]:
    return hashlib.sha256(x_guest_key.encode()).hexdigest() if x_guest_key else None


def _owner_key(user, guest):
    if user is not None:
        return None
    if not guest:
        raise HTTPException(401, "Sign in or supply X-Guest-Key")
    return guest


def _assert_trip_access(trip, user, guest, share_token=None) -> Trip:
    if trip is None:
        raise HTTPException(404, "Trip not found")
    if share_token and trip.is_shared and trip.share_token == share_token:
        return trip
    if trip.user_id is not None:
        if user and trip.user_id == user.id:
            return trip
    elif not user and guest and trip.guest_token == guest:
        return trip
    raise HTTPException(403, "You do not have access to this trip")


@router.get("/health", response_model=HealthResponse)
async def health_check(response: Response):
    """Service & database health check. Does not reveal secrets."""
    settings = get_settings()
    ok, db_status = await check_database_health()
    if not ok:
        response.status_code = 503
    return HealthResponse(
        status="ok" if ok else "degraded",
        version=settings.app_version,
        demo_mode=settings.demo_mode,
        database=db_status,
    )


@router.get("/config", response_model=ConfigResponse)
async def get_config():
    """Returns application configuration, default cities, currency, and legal disclaimers."""
    settings = get_settings()
    return ConfigResponse(
        app_name=settings.app_name,
        version=settings.app_version,
        demo_mode=settings.demo_mode,
    )


# ── Destinations ─────────────────────────────────────────────────────

@router.get("/destinations", response_model=List[DestinationBrief])
async def list_destinations(
    region: Optional[str] = Query(None, description="Filter by region"),
    state: Optional[str] = Query(None, description="Filter by state"),
    destination_type: Optional[str] = Query(None, description="Filter by type"),
    interest: Optional[str] = Query(None, description="Filter by interest tag"),
    is_hidden_gem: Optional[bool] = Query(None, description="Filter hidden gems"),
    search: Optional[str] = Query(None, description="Keyword search across name/state/region/description"),
    max_budget_per_day_paise: Optional[int] = Query(None, ge=0),
    max_duration_days: Optional[int] = Query(None, ge=1, le=30),
    season_month: Optional[int] = Query(None, ge=1, le=12),
    crowd_level: Optional[str] = Query(None),
    difficulty_level: Optional[str] = Query(None),
    sort_by: str = Query("id", description="id|name|budget_asc|budget_desc|duration_asc|duration_desc|hidden_gems"),
    limit: int = Query(100, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """List published destinations from DB with search, filtering, sorting, and pagination."""
    service = TripServiceDB(db)
    return await service.list_destinations(
        region=region,
        state=state,
        destination_type=destination_type,
        interest=interest,
        is_hidden_gem=is_hidden_gem,
        search=search,
        max_budget_per_day_paise=max_budget_per_day_paise,
        max_duration_days=max_duration_days,
        season_month=season_month,
        crowd_level=crowd_level,
        difficulty_level=difficulty_level,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )


@router.get("/destinations/search")
async def search_destinations_paginated(
    search: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    destination_type: Optional[str] = Query(None),
    interest: Optional[str] = Query(None),
    is_hidden_gem: Optional[bool] = Query(None),
    max_budget_per_day_paise: Optional[int] = Query(None, ge=0),
    max_duration_days: Optional[int] = Query(None, ge=1, le=30),
    season_month: Optional[int] = Query(None, ge=1, le=12),
    crowd_level: Optional[str] = Query(None),
    difficulty_level: Optional[str] = Query(None),
    sort_by: str = Query("name"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """Paginated destination search envelope (`items`, `total`, `limit`, `offset`)."""
    service = TripServiceDB(db)
    return await service.list_destinations_paginated(
        search=search,
        region=region,
        state=state,
        destination_type=destination_type,
        interest=interest,
        is_hidden_gem=is_hidden_gem,
        max_budget_per_day_paise=max_budget_per_day_paise,
        max_duration_days=max_duration_days,
        season_month=season_month,
        crowd_level=crowd_level,
        difficulty_level=difficulty_level,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )


@router.get("/destinations/nearby")
async def list_nearby_destinations(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(350.0, gt=0, le=3000),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Find nearby destinations within radius_km ordered by Haversine distance."""
    return await TripServiceDB(db).get_nearby(latitude, longitude, radius_km, limit)


@router.get("/destinations/compare")
async def compare_destinations(
    ids: str = Query(..., description="Comma-separated destination IDs (2 to 4)"),
    db: AsyncSession = Depends(get_db),
):
    """Compare 2 to 4 destinations side-by-side from database records."""
    try:
        dest_ids = [int(x.strip()) for x in ids.split(",") if x.strip()]
    except ValueError:
        raise HTTPException(status_code=400, detail="ids must be comma-separated integers")
    if len(dest_ids) < 2 or len(dest_ids) > 4:
        raise HTTPException(status_code=400, detail="Provide between 2 and 4 destination IDs")
    service = TripServiceDB(db)
    details = []
    for did in dest_ids:
        detail = await service.get_destination_detail(did)
        if detail:
            details.append(detail.model_dump())
    return {"destinations": details, "count": len(details)}


@router.get("/destinations/{destination_id}", response_model=DestinationDetail)
async def get_destination(destination_id: int, db: AsyncSession = Depends(get_db)):
    detail = await TripServiceDB(db).get_destination_detail(destination_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Destination not found")
    return detail


@router.get("/destinations/{destination_id}/attractions", response_model=List[AttractionOut])
async def get_destination_attractions(destination_id: int, db: AsyncSession = Depends(get_db)):
    attractions = await TripServiceDB(db).get_attractions(destination_id)
    if not attractions:
        raise HTTPException(status_code=404, detail="Destination or attractions not found")
    return attractions


@router.get("/destinations/{destination_id}/accommodations", response_model=List[AccommodationOut])
async def get_destination_accommodations(destination_id: int, db: AsyncSession = Depends(get_db)):
    accommodations = await TripServiceDB(db).get_accommodations(destination_id)
    if not accommodations:
        raise HTTPException(status_code=404, detail="Destination or accommodations not found")
    return accommodations


@router.get("/destinations/{destination_id}/weather", response_model=WeatherOut)
async def get_destination_weather_endpoint(destination_id: int, db: AsyncSession = Depends(get_db)):
    weather = await TripServiceDB(db).get_weather(destination_id)
    if not weather:
        raise HTTPException(status_code=404, detail="Destination not found")
    return WeatherOut(**weather)


@router.get("/destinations/{destination_id}/map")
async def get_destination_map(destination_id: int, db: AsyncSession = Depends(get_db)):
    """Return OpenStreetMap center, markers, distances, and navigation links."""
    data = await TripServiceDB(db).get_map_data(destination_id)
    if not data:
        raise HTTPException(status_code=404, detail="Destination not found")
    return data


@router.get("/destinations/{destination_id}/transport", response_model=List[TransportOptionOut])
async def get_transport_options(
    destination_id: int,
    origin_city: str = Query(..., description="Starting city name"),
    db: AsyncSession = Depends(get_db),
):
    options = await TripServiceDB(db).get_transport_options(origin_city, destination_id)
    if not options:
        raise HTTPException(status_code=404, detail="No transport options found")
    return options


# ── Trip Planning & Itinerary ────────────────────────────────────────

@router.post("/trips/preview", response_model=TripPreviewResponse)
async def preview_trip(prefs: TripPreferencesRequest, db: AsyncSession = Depends(get_db)):
    """Generate ranked destination recommendations from DB (guest-accessible)."""
    return await TripServiceDB(db).preview_trip(prefs)


@router.post("/trips/generate", response_model=GeneratedItineraryOut)
async def generate_trip_itinerary(req: GenerateItineraryRequest, db: AsyncSession = Depends(get_db)):
    itinerary = await TripServiceDB(db).generate_itinerary(
        destination_id=req.destination_id,
        duration_days=req.duration_days,
        traveler_count=req.traveler_count,
        pace=req.pace,
        start_date=req.start_date,
        interests=req.interests,
    )
    if not itinerary:
        raise HTTPException(status_code=404, detail="Destination not found")
    return GeneratedItineraryOut(**itinerary)


@router.post("/trips/{destination_id}/budget", response_model=BudgetBreakdown)
async def calculate_trip_budget(
    destination_id: int,
    prefs: TripPreferencesRequest,
    db: AsyncSession = Depends(get_db),
):
    breakdown = await TripServiceDB(db).calculate_budget_breakdown(destination_id, prefs)
    if not breakdown:
        raise HTTPException(status_code=404, detail="Destination not found")
    return breakdown


@router.post("/trips/{destination_id}/budget/optimize")
async def optimize_trip_budget(
    destination_id: int,
    prefs: TripPreferencesRequest,
    important_labels: Optional[List[str]] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    result = await TripServiceDB(db).optimize_destination_budget(
        destination_id, prefs, important_labels=important_labels
    )
    if not result:
        raise HTTPException(status_code=404, detail="Destination not found")
    return result


@router.post("/trips/{destination_id}/itinerary/regenerate-day", response_model=GeneratedItineraryOut)
async def regenerate_day_endpoint(
    destination_id: int,
    req: TripRegenerateDayRequest,
    db: AsyncSession = Depends(get_db),
):
    updated = await TripServiceDB(db).regenerate_day(
        destination_id=destination_id,
        current_itinerary=req.current_itinerary,
        day_number=req.day_number,
        pace=req.pace,
        interests=req.interests,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Destination not found")
    return GeneratedItineraryOut(**updated)


@router.post("/trips/{destination_id}/itinerary/optimize-route", response_model=GeneratedItineraryOut)
async def optimize_route_endpoint(
    destination_id: int,
    req: TripOptimizeRouteRequest,
    db: AsyncSession = Depends(get_db),
):
    updated = await TripServiceDB(db).optimize_route(
        destination_id=destination_id,
        current_itinerary=req.current_itinerary,
        day_number=req.day_number,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Destination not found")
    return GeneratedItineraryOut(**updated)


@router.post("/trips/{destination_id}/ai-assist")
async def ai_assist_plan(
    destination_id: int,
    preferences: Dict[str, Any],
    db: AsyncSession = Depends(get_db),
):
    plan = await TripServiceDB(db).get_ai_plan(destination_id, preferences)
    if not plan:
        raise HTTPException(status_code=404, detail="Destination not found")
    return plan


@router.post("/trips/{destination_id}/ai-ask")
async def ai_ask_question(
    destination_id: int,
    req: AIQuestionRequest,
    db: AsyncSession = Depends(get_db),
):
    ans = await TripServiceDB(db).answer_ai_question(
        destination_id=destination_id,
        question=req.question,
        origin_city=req.origin_city,
        duration_days=req.duration_days,
        budget_amount=req.budget_amount,
        budget_basis=req.budget_basis,
        traveler_count=req.traveler_count,
        itinerary_summary=req.itinerary_summary,
    )
    if not ans:
        raise HTTPException(status_code=404, detail="Destination not found")
    return ans


# ── Saved Trips Management (Persistent + Ownership Enforced) ─────────

@router.post("/trips", status_code=status.HTTP_201_CREATED)
async def save_trip(
    req: TripSaveRequest,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    req.guest_token = _owner_key(user, guest)
    return await TripServiceDB(db).save_trip(req, user_id=user.id if user else None)


@router.get("/trips")
async def list_trips(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TripRepository(db)
    trips = await repo.list_trips(
        user_id=user.id if user else None,
        guest_token=_owner_key(user, guest),
        limit=limit,
        offset=offset,
    )
    return [_trip_to_dict(t) for t in trips]


@router.get("/trips/shared/{share_token}")
async def get_shared_trip(share_token: str, db: AsyncSession = Depends(get_db)):
    trip = await TripRepository(db).get_trip_by_share_token(share_token)
    if not trip:
        raise HTTPException(status_code=404, detail="Shared trip not found")
    return _trip_to_dict(trip)


@router.post("/trips/sync")
async def sync_trips_batch(
    req: TripSyncBatchRequest,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Idempotent offline synchronization batch endpoint with optimistic version checks."""
    repo = TripRepository(db)
    service = TripServiceDB(db)
    results = []
    for op in req.operations:
        if op.operation == "delete" and op.trip_id:
            existing = await repo.get_trip_by_id(op.trip_id)
            if existing:
                _assert_trip_access(existing, user, guest)
                await repo.delete_trip(existing)
                results.append({"client_trip_id": op.client_trip_id, "status": "deleted"})
            else:
                results.append({"client_trip_id": op.client_trip_id, "status": "skipped"})
        elif op.payload is not None:
            if op.trip_id:
                existing = await repo.get_trip_by_id(op.trip_id)
                if existing:
                    _assert_trip_access(existing, user, guest)
                    if op.expected_sync_version is not None and existing.sync_version != op.expected_sync_version:
                        results.append({
                            "client_trip_id": op.client_trip_id,
                            "status": "conflict",
                            "server_trip": _trip_to_dict(existing),
                        })
                        continue
                    updated = await repo.update_trip(
                        existing,
                        title=op.payload.title,
                        pace=op.payload.pace,
                        traveler_count=op.payload.traveler_count,
                        budget_amount_paise=op.payload.budget_amount_paise,
                        status=op.payload.status,
                        itinerary_data=op.payload.itinerary_data,
                    )
                    results.append({"client_trip_id": op.client_trip_id, "status": "updated", "trip": _trip_to_dict(updated)})
                    continue
            op.payload.guest_token = _owner_key(user, guest)
            op.payload.client_trip_id = op.client_trip_id
            saved = await service.save_trip(op.payload, user_id=user.id if user else None)
            results.append({"client_trip_id": op.client_trip_id, "status": "synced", "trip": saved})
    return {"results": results}


@router.get("/trips/{trip_id}")
async def get_saved_trip(
    trip_id: int,
    share_token: Optional[str] = Query(None),
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    trip = await TripRepository(db).get_trip_by_id(trip_id)
    return _trip_to_dict(_assert_trip_access(trip, user, guest, share_token))


@router.patch("/trips/{trip_id}")
async def update_saved_trip(
    trip_id: int,
    req: TripUpdateRequest,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TripRepository(db)
    trip = _assert_trip_access(await repo.get_trip_by_id(trip_id), user, guest)
    if req.expected_sync_version is not None and trip.sync_version != req.expected_sync_version:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Sync conflict: server version is {trip.sync_version}.",
        )
    updated = await repo.update_trip(
        trip,
        title=req.title,
        pace=req.pace,
        traveler_count=req.traveler_count,
        budget_amount_paise=req.budget_amount_paise,
        status=req.status,
        itinerary_data=req.itinerary_data,
    )
    return _trip_to_dict(updated)


@router.delete("/trips/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_saved_trip(
    trip_id: int,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TripRepository(db)
    trip = _assert_trip_access(await repo.get_trip_by_id(trip_id), user, guest)
    await repo.delete_trip(trip)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/trips/{trip_id}/share")
async def share_trip(
    trip_id: int,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TripRepository(db)
    trip = _assert_trip_access(await repo.get_trip_by_id(trip_id), user, guest)
    trip = await repo.enable_trip_sharing(trip)
    return {"trip_id": trip.id, "share_token": trip.share_token, "is_shared": trip.is_shared}


# ── Expense Tracker ──────────────────────────────────────────────────

@router.post("/trips/{trip_id}/expenses", response_model=TripExpenseOut, status_code=status.HTTP_201_CREATED)
async def add_trip_expense(
    trip_id: int,
    req: TripExpenseCreate,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TripRepository(db)
    _assert_trip_access(await repo.get_trip_by_id(trip_id), user, guest)
    return await repo.add_expense(
        trip_id=trip_id,
        category=req.category,
        title=req.title,
        amount_paise=req.amount_paise,
        paid_by=req.paid_by,
        split_among_count=req.split_among_count,
        is_shared=req.is_shared,
        notes=req.notes,
    )


@router.get("/trips/{trip_id}/expenses")
async def get_trip_expenses(
    trip_id: int,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TripRepository(db)
    trip = _assert_trip_access(await repo.get_trip_by_id(trip_id), user, guest)
    return await TripServiceDB(db).get_expense_summary(trip)


@router.delete("/trips/{trip_id}/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_trip_expense(
    trip_id: int,
    expense_id: int,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TripRepository(db)
    _assert_trip_access(await repo.get_trip_by_id(trip_id), user, guest)
    deleted = await repo.delete_expense(trip_id, expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Expense not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ── Packing & Preparation Checklists ─────────────────────────────────

@router.post("/trips/{trip_id}/checklists", response_model=TripChecklistOut, status_code=status.HTTP_201_CREATED)
async def add_checklist_item(
    trip_id: int,
    req: TripChecklistCreate,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TripRepository(db)
    _assert_trip_access(await repo.get_trip_by_id(trip_id), user, guest)
    return await repo.add_checklist_item(
        trip_id=trip_id,
        title=req.title,
        checklist_type=req.checklist_type,
        category=req.category,
    )


@router.get("/trips/{trip_id}/checklists", response_model=List[TripChecklistOut])
async def list_checklist_items(
    trip_id: int,
    checklist_type: Optional[str] = Query(None),
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TripRepository(db)
    _assert_trip_access(await repo.get_trip_by_id(trip_id), user, guest)
    return await repo.list_checklist_items(trip_id, checklist_type=checklist_type)


@router.patch("/trips/{trip_id}/checklists/{item_id}", response_model=TripChecklistOut)
async def toggle_checklist_item(
    trip_id: int,
    item_id: int,
    req: TripChecklistToggle,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TripRepository(db)
    _assert_trip_access(await repo.get_trip_by_id(trip_id), user, guest)
    item = await repo.toggle_checklist_item(trip_id, item_id, req.is_checked)
    if not item:
        raise HTTPException(status_code=404, detail="Checklist item not found")
    return item


@router.delete("/trips/{trip_id}/checklists/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_checklist_item(
    trip_id: int,
    item_id: int,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TripRepository(db)
    _assert_trip_access(await repo.get_trip_by_id(trip_id), user, guest)
    if not await repo.delete_checklist_item(trip_id, item_id):
        raise HTTPException(status_code=404, detail="Checklist item not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ── Feedback (Persisted) ─────────────────────────────────────────────

@router.post("/feedback", status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    feedback: FeedbackCreate,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    if feedback.trip_id is not None:
        _assert_trip_access(await TripRepository(db).get_trip_by_id(feedback.trip_id), user, guest)
    actual_paise = round(feedback.actual_cost * 100) if feedback.actual_cost is not None else None
    fb = await TripRepository(db).create_feedback(
        rating=feedback.rating,
        feedback_reason=feedback.feedback_reason,
        trip_id=feedback.trip_id,
        item_id=feedback.item_id,
        user_id=user.id if user else None,
        actual_cost_paise=actual_paise,
    )
    return {"id": fb.id, "status": "received", "message": "Thank you for your feedback!"}


# ── Booking Attribution (Persisted) ──────────────────────────────────

@router.post("/booking-clicks", status_code=status.HTTP_201_CREATED)
async def record_booking_click(
    click: BookingClickCreate,
    guest: Optional[str] = Depends(guest_identity),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    if click.trip_id is not None:
        _assert_trip_access(await TripRepository(db).get_trip_by_id(click.trip_id), user, guest)
    record = await TripRepository(db).create_booking_click(
        provider=click.provider,
        destination_url=click.destination_url,
        trip_id=click.trip_id,
        destination_id=click.destination_id,
        item_id=click.item_id,
        user_id=user.id if user else None,
        attribution_id=click.attribution_id,
    )
    return {
        "id": record.id,
        "status": "recorded",
        "provider": record.provider,
        "affiliate_disclosure": "Outbound partner link; bookings are completed directly on the partner website.",
    }
