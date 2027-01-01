"""TripWise AI — Pydantic API schemas."""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, Field, field_validator, model_validator


# ── Auth ─────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    display_name: str = Field(default="Traveler", max_length=100)

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    expires_in: int = 3600
    token_type: str = "bearer"
    user_id: int
    email: str = ""
    display_name: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., min_length=16)


class GoogleSignInRequest(BaseModel):
    id_token: str = Field(..., min_length=10)


class UserProfileUpdate(BaseModel):
    display_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    preferred_language: Optional[str] = Field(default=None, max_length=10)
    home_city: Optional[str] = Field(default=None, max_length=100)
    preferred_budget_basis: Optional[str] = None
    preferred_pace: Optional[str] = None
    preferred_interests: Optional[List[str]] = None

    @field_validator("preferred_budget_basis")
    @classmethod
    def validate_pref_budget_basis(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in ("per_person", "total_group"):
            raise ValueError("preferred_budget_basis must be 'per_person' or 'total_group'")
        return v

    @field_validator("preferred_pace")
    @classmethod
    def validate_pref_pace(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in ("relaxed", "moderate", "fast"):
            raise ValueError("preferred_pace must be 'relaxed', 'moderate', or 'fast'")
        return v


class UserOut(BaseModel):
    id: int
    email: str
    display_name: str
    preferred_language: str
    home_city: Optional[str] = None
    preferred_budget_basis: str = "per_person"
    preferred_pace: str = "moderate"
    preferred_interests: Optional[List[str]] = None
    is_active: bool = True
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Destinations ─────────────────────────────────────────────────────

class DestinationBrief(BaseModel):
    id: int
    name: str
    slug: str
    state: str
    region: Optional[str] = None
    description: str
    latitude: float
    longitude: float
    destination_type: str
    difficulty_level: str = "easy"
    average_daily_budget_paise: int = 200000
    best_months: Optional[dict] = None
    average_recommended_days: int
    tags: Optional[list] = None
    image_url: Optional[str] = None
    is_hidden_gem: bool = False
    last_verified_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class AttractionFeeOut(BaseModel):
    id: int
    fee_type: str
    amount_paise: int
    amount_display: str = ""
    currency: str = "INR"
    applicable_group: str
    verification_status: str
    source_url: Optional[str] = None

    model_config = {"from_attributes": True}

    @model_validator(mode="after")
    def set_display(self):
        self.amount_display = f"₹{self.amount_paise / 100:.0f}"
        return self


class AttractionOut(BaseModel):
    id: int
    name: str
    description: str
    category: str
    latitude: float
    longitude: float
    typical_visit_duration_minutes: int
    opening_hours: Optional[dict] = None
    permit_required: bool = False
    is_hidden_gem: bool = False
    fees: List[AttractionFeeOut] = []

    model_config = {"from_attributes": True}


class AccommodationOut(BaseModel):
    id: int
    name: str
    accommodation_type: str
    indicative_price_paise: Optional[int] = None
    price_display: str = ""
    occupancy_basis: str
    max_guests: int
    rating: Optional[float] = None
    review_count: Optional[int] = None
    amenities: Optional[dict] = None
    verification_status: str
    source_url: Optional[str] = None

    model_config = {"from_attributes": True}

    @model_validator(mode="after")
    def set_display(self):
        if self.indicative_price_paise is not None:
            self.price_display = f"₹{self.indicative_price_paise / 100:.0f}"
        else:
            self.price_display = "Price unavailable"
        return self


class SeasonalConditionOut(BaseModel):
    month: int
    weather_summary: str
    crowd_level: str
    crowd_evidence: str
    accessibility_status: str
    risk_notes: Optional[str] = None
    source_url: Optional[str] = None

    model_config = {"from_attributes": True}


class DestinationDetail(DestinationBrief):
    seasonal_risks: Optional[dict] = None
    source_url: Optional[str] = None
    last_verified_at: Optional[datetime] = None
    attractions: List[AttractionOut] = []
    accommodations: List[AccommodationOut] = []
    seasonal_conditions: List[SeasonalConditionOut] = []


class TransportOptionOut(BaseModel):
    id: int
    origin_name: str
    destination_name: str
    transport_type: str
    provider: Optional[str] = None
    estimated_price_paise: Optional[int] = None
    price_display: str = ""
    price_basis: str
    estimated_duration_minutes: Optional[int] = None
    duration_display: str = ""
    source_url: Optional[str] = None
    verification_status: str

    model_config = {"from_attributes": True}

    @model_validator(mode="after")
    def set_displays(self):
        if self.estimated_price_paise is not None:
            self.price_display = f"₹{self.estimated_price_paise / 100:.0f}"
        else:
            self.price_display = "Price unavailable"
        if self.estimated_duration_minutes:
            hours = self.estimated_duration_minutes // 60
            mins = self.estimated_duration_minutes % 60
            self.duration_display = f"{hours}h {mins}m" if hours else f"{mins}m"
        return self


# ── Trip Planning ────────────────────────────────────────────────────

class TripPreferencesRequest(BaseModel):
    origin_city: str = Field(..., min_length=2, max_length=200)
    destination_preference: str = Field(default="anywhere")  # "anywhere", state name, or dest slug
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    duration_days: int = Field(default=3, ge=1, le=30)
    budget_amount: float = Field(..., gt=0, description="Budget in INR")
    budget_basis: str = Field(default="per_person")  # per_person | total_group
    traveler_count: int = Field(default=1, ge=1, le=50)
    transport_preferences: List[str] = Field(default_factory=lambda: ["train", "bus"])
    interests: List[str] = Field(default_factory=lambda: ["nature"])
    accommodation_preference: str = Field(default="budget")  # budget | mid_range | any
    crowd_preference: str = Field(default="any")  # low | moderate | any
    trip_type: str = Field(default="friends")  # solo | couple | family | friends

    @field_validator("budget_basis")
    @classmethod
    def validate_budget_basis(cls, v: str) -> str:
        if v not in ("per_person", "total_group"):
            raise ValueError("budget_basis must be 'per_person' or 'total_group'")
        return v

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date and self.end_date:
            if self.end_date <= self.start_date:
                raise ValueError("end_date must be after start_date")
            self.duration_days = (self.end_date - self.start_date).days
        return self


# ── Recommendation Results ───────────────────────────────────────────

class RecommendationScore(BaseModel):
    budget_score: float = 0.0
    interest_score: float = 0.0
    seasonal_score: float = 0.0
    convenience_score: float = 0.0
    crowd_score: float = 0.0
    total_score: float = 0.0


class DestinationRecommendation(BaseModel):
    destination: DestinationBrief
    estimated_cost_per_person_paise: int
    estimated_cost_display: str = ""
    estimated_travel_cost_paise: int = 0
    travel_cost_display: str = ""
    suggested_days: int
    seasonal_suitability: str = "good"
    crowd_level: str = "unknown"
    crowd_evidence: str = "unknown"
    travel_time_display: str = ""
    match_reason: str = ""
    warnings: List[str] = []
    scores: RecommendationScore = RecommendationScore()

    @model_validator(mode="after")
    def set_displays(self):
        self.estimated_cost_display = f"₹{self.estimated_cost_per_person_paise / 100:,.0f}"
        self.travel_cost_display = f"₹{self.estimated_travel_cost_paise / 100:,.0f}"
        return self


class TripPreviewResponse(BaseModel):
    preferences: TripPreferencesRequest
    recommendations: List[DestinationRecommendation]
    total_candidates: int = 0
    demo_mode: bool = False


# ── Budget ───────────────────────────────────────────────────────────

class CostLineItem(BaseModel):
    category: str
    label: str
    amount_paise: int
    amount_display: str = ""
    cost_basis: str  # per_person, per_group, per_room_per_night, etc.
    quantity: int = 1
    is_estimated: bool = True
    is_shared: bool = False
    source: Optional[str] = None
    notes: Optional[str] = None

    @model_validator(mode="after")
    def set_display(self):
        self.amount_display = f"₹{self.amount_paise / 100:,.0f}"
        return self


class BudgetBreakdown(BaseModel):
    line_items: List[CostLineItem]
    total_cost_paise: int
    total_cost_display: str = ""
    per_person_cost_paise: int
    per_person_cost_display: str = ""
    budget_limit_paise: int
    budget_limit_display: str = ""
    remaining_paise: int
    remaining_display: str = ""
    is_over_budget: bool = False
    traveler_count: int = 1
    missing_costs: List[str] = []
    warnings: List[str] = []
    demo_mode: bool = False

    @model_validator(mode="after")
    def set_displays(self):
        self.total_cost_display = f"₹{self.total_cost_paise / 100:,.0f}"
        self.per_person_cost_display = f"₹{self.per_person_cost_paise / 100:,.0f}"
        self.budget_limit_display = f"₹{self.budget_limit_paise / 100:,.0f}"
        remaining = self.remaining_paise
        sign = "" if remaining >= 0 else "-"
        self.remaining_display = f"{sign}₹{abs(remaining) / 100:,.0f}"
        self.is_over_budget = remaining < 0
        return self


# ── Itinerary ────────────────────────────────────────────────────────

class TripItemOut(BaseModel):
    id: Optional[int] = None
    item_type: str
    title: str
    description: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    visit_duration_minutes: int = 60
    estimated_cost_paise: int = 0
    cost_display: str = ""
    cost_basis: str = "per_person"
    transport_to_next_minutes: Optional[int] = None
    sequence_number: int = 0

    model_config = {"from_attributes": True}

    @model_validator(mode="after")
    def set_display(self):
        self.cost_display = f"₹{self.estimated_cost_paise / 100:,.0f}"
        return self


class TripDayOut(BaseModel):
    id: Optional[int] = None
    day_number: int
    date: Optional[date] = None
    estimated_daily_cost_paise: int = 0
    daily_cost_display: str = ""
    notes: Optional[str] = None
    items: List[TripItemOut] = []

    model_config = {"from_attributes": True}

    @model_validator(mode="after")
    def set_display(self):
        self.daily_cost_display = f"₹{self.estimated_daily_cost_paise / 100:,.0f}"
        return self


class TripOut(BaseModel):
    id: int
    origin_name: str
    destination_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    duration_days: int
    traveler_count: int
    budget_amount_paise: int
    budget_display: str = ""
    budget_basis: str
    status: str
    total_estimated_cost_paise: Optional[int] = None
    total_cost_display: str = ""
    days: List[TripDayOut] = []
    created_at: datetime

    model_config = {"from_attributes": True}

    @model_validator(mode="after")
    def set_displays(self):
        self.budget_display = f"₹{self.budget_amount_paise / 100:,.0f}"
        if self.total_estimated_cost_paise is not None:
            self.total_cost_display = f"₹{self.total_estimated_cost_paise / 100:,.0f}"
        return self


# ── Feedback ─────────────────────────────────────────────────────────

class FeedbackCreate(BaseModel):
    trip_id: Optional[int] = None
    item_id: Optional[int] = None
    rating: int = Field(..., ge=1, le=5)
    feedback_reason: Optional[str] = None
    actual_cost: Optional[float] = None  # in INR


class BookingClickCreate(BaseModel):
    trip_id: Optional[int] = None
    destination_id: Optional[int] = None
    item_id: Optional[int] = None
    provider: str = Field(..., min_length=1, max_length=100)
    destination_url: str = Field(..., min_length=5, max_length=1000)
    attribution_id: Optional[str] = None


# ── Health & Configuration ──────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "0.1.0"
    demo_mode: bool = False
    database: str = "unknown"


class ConfigResponse(BaseModel):
    app_name: str = "TripWise AI"
    version: str = "1.0.0"
    demo_mode: bool = True
    default_origin_cities: List[str] = [
        "New Delhi",
        "Bengaluru",
        "Mumbai",
        "Kolkata",
        "Chennai",
        "Hyderabad",
        "Pune",
        "Jaipur",
    ]
    supported_budget_bases: List[str] = ["per_person", "total_group"]
    supported_paces: List[str] = ["relaxed", "moderate", "fast"]
    currency: str = "INR"
    currency_symbol: str = "₹"
    legal_disclaimer: str = (
        "TripWise AI provides estimated travel costs, itineraries, and seasonal advice "
        "for informational purposes. Live train, bus, flight, and hotel bookings are completed "
        "on official partner sites. Always check current weather and local advisories before traveling."
    )


# ── Detailed Itinerary Schemas ────────────────────────────────────────

class ActivityOut(BaseModel):
    id: int
    name: str
    description: str
    category: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    time_slot: str
    start_time: str
    end_time: str
    visit_duration_minutes: int
    travel_time_to_next_minutes: int = 0
    distance_to_next_km: float = 0.0
    entry_fee_paise: int = 0
    entry_fee_display: str = ""
    local_transport_cost_paise: int = 0
    local_transport_display: str = ""
    permit_required: bool = False
    is_hidden_gem: bool = False
    booking_url: Optional[str] = None
    notes: Optional[str] = None

    @model_validator(mode="after")
    def set_displays(self):
        self.entry_fee_display = f"₹{self.entry_fee_paise / 100:,.0f}"
        self.local_transport_display = f"₹{self.local_transport_cost_paise / 100:,.0f}"
        return self


class MealBreakOut(BaseModel):
    meal_type: str
    time_slot: str
    suggestion: str
    estimated_cost_paise: int
    estimated_cost_display: str = ""

    @model_validator(mode="after")
    def set_displays(self):
        self.estimated_cost_display = f"₹{self.estimated_cost_paise / 100:,.0f}"
        return self


class ItineraryDayPlanOut(BaseModel):
    day_number: int
    date_str: Optional[str] = None
    title: str
    theme: str
    activities: List[ActivityOut] = []
    meal_breaks: List[MealBreakOut] = []
    daily_spend_paise: int = 0
    daily_spend_display: str = ""
    daily_travel_time_minutes: int = 0
    daily_distance_km: float = 0.0
    warnings: List[str] = []
    is_provisional: bool = False

    @model_validator(mode="after")
    def set_displays(self):
        self.daily_spend_display = f"₹{self.daily_spend_paise / 100:,.0f}"
        return self


class GeneratedItineraryOut(BaseModel):
    destination_id: int
    destination_name: str
    duration_days: int
    traveler_count: int
    pace: str
    days: List[ItineraryDayPlanOut] = []
    total_spend_paise: int
    total_spend_display: str = ""
    total_entry_fees_paise: int
    total_entry_fees_display: str = ""
    total_local_transport_paise: int
    total_local_transport_display: str = ""
    warnings: List[str] = []

    @model_validator(mode="after")
    def set_displays(self):
        self.total_spend_display = f"₹{self.total_spend_paise / 100:,.0f}"
        self.total_entry_fees_display = f"₹{self.total_entry_fees_paise / 100:,.0f}"
        self.total_local_transport_display = f"₹{self.total_local_transport_paise / 100:,.0f}"
        return self


# ── Trip Save & Edit Schemas ──────────────────────────────────────────

class GenerateItineraryRequest(BaseModel):
    destination_id: int
    origin_city: str = "New Delhi"
    duration_days: int = Field(default=3, ge=1, le=14)
    traveler_count: int = Field(default=1, ge=1, le=20)
    budget_amount: float = Field(default=15000.0, gt=0)
    budget_basis: str = Field(default="per_person")
    pace: str = Field(default="moderate")
    interests: List[str] = []
    start_date: Optional[date] = None


class TripSaveRequest(BaseModel):
    title: str = "My India Adventure"
    origin_name: str
    destination_id: int
    duration_days: int = Field(..., ge=1, le=30)
    traveler_count: int = Field(..., ge=1, le=50)
    budget_amount_paise: int = Field(..., gt=0)
    budget_basis: str
    pace: str = "moderate"
    status: str = "saved"
    itinerary_data: Optional[dict] = None
    guest_token: Optional[str] = None
    client_trip_id: Optional[str] = None


class TripUpdateRequest(BaseModel):
    title: Optional[str] = None
    pace: Optional[str] = None
    traveler_count: Optional[int] = Field(default=None, ge=1, le=50)
    budget_amount_paise: Optional[int] = Field(default=None, gt=0)
    status: Optional[str] = None
    itinerary_data: Optional[dict] = None
    expected_sync_version: Optional[int] = None


class TripExpenseCreate(BaseModel):
    category: str = Field(..., min_length=1, max_length=50)
    title: str = Field(..., min_length=1, max_length=200)
    amount_paise: int = Field(..., gt=0)
    paid_by: str = Field(default="Self", max_length=100)
    split_among_count: int = Field(default=1, ge=1, le=50)
    is_shared: bool = True
    notes: Optional[str] = None


class TripExpenseOut(BaseModel):
    id: int
    trip_id: int
    category: str
    title: str
    amount_paise: int
    currency: str = "INR"
    paid_by: str
    split_among_count: int
    is_shared: bool
    notes: Optional[str] = None
    incurred_at: datetime

    model_config = {"from_attributes": True}


class TripChecklistCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    checklist_type: str = Field(default="packing")
    category: str = Field(default="general", max_length=50)


class TripChecklistToggle(BaseModel):
    is_checked: bool


class TripChecklistOut(BaseModel):
    id: int
    trip_id: int
    checklist_type: str
    title: str
    category: str
    is_checked: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AIQuestionRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)
    origin_city: str = "New Delhi"
    duration_days: int = Field(default=3, ge=1, le=30)
    budget_amount: float = Field(default=15000.0, gt=0)
    budget_basis: str = "per_person"
    traveler_count: int = Field(default=1, ge=1, le=50)
    itinerary_summary: Optional[dict] = None


class TripBookingClickCreate(BaseModel):
    trip_id: Optional[int] = None
    destination_id: Optional[int] = None
    item_id: Optional[int] = None
    provider: str
    destination_url: str
    attribution_id: Optional[str] = None


class TripRegenerateDayRequest(BaseModel):
    day_number: int = Field(..., ge=1)
    pace: Optional[str] = "moderate"
    interests: Optional[List[str]] = None
    current_itinerary: dict


class TripOptimizeRouteRequest(BaseModel):
    day_number: int = Field(..., ge=1)
    current_itinerary: dict


class TripSyncOperation(BaseModel):
    client_trip_id: str
    operation: str = "upsert"  # upsert | delete
    trip_id: Optional[int] = None
    expected_sync_version: Optional[int] = None
    payload: Optional[TripSaveRequest] = None


class TripSyncBatchRequest(BaseModel):
    operations: List[TripSyncOperation]


# ── Weather Schemas ───────────────────────────────────────────────────

class WeatherOut(BaseModel):
    temperature_celsius: float
    condition_description: str
    precipitation_probability_pct: int
    is_live_forecast: bool
    source: str
    last_updated: str
    safety_advisories: List[str] = []

