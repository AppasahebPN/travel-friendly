"""TripWise AI — SQLAlchemy ORM models.

All monetary amounts stored as integer paise (1/100 INR) for precision.
All timestamps are timezone-aware (UTC).
Uses dialect-safe variants so PostgreSQL/PostGIS and SQLite (tests/local) both work cleanly.
"""

from __future__ import annotations

import enum
from datetime import datetime, date, timezone
from typing import Optional, List

from sqlalchemy import (
    String, Text, Integer, BigInteger, Float, Boolean, Date, DateTime,
    ForeignKey, Index, UniqueConstraint, JSON,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base

# Dialect-safe column types (PostgreSQL uses BIGINT + JSONB; SQLite uses INTEGER + JSON)
PKBigInt = BigInteger().with_variant(Integer(), "sqlite")
JSONType = JSON().with_variant(JSONB(), "postgresql")


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ── Enums ────────────────────────────────────────────────────────────

class DestinationType(str, enum.Enum):
    MOUNTAIN = "mountain"
    BEACH = "beach"
    WATERFALL = "waterfall"
    HISTORICAL = "historical"
    NATURE = "nature"
    TREKKING = "trekking"
    CULTURAL = "cultural"
    HILL_STATION = "hill_station"
    DESERT = "desert"
    LAKE = "lake"
    ISLAND = "island"
    PILGRIMAGE = "pilgrimage"
    WILDLIFE = "wildlife"
    ADVENTURE = "adventure"


class PublishStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class AttractionCategory(str, enum.Enum):
    VIEWPOINT = "viewpoint"
    TEMPLE = "temple"
    FORT = "fort"
    MUSEUM = "museum"
    WATERFALL = "waterfall"
    BEACH = "beach"
    LAKE = "lake"
    TREK = "trek"
    MARKET = "market"
    PARK = "park"
    CAVE = "cave"
    WILDLIFE = "wildlife"
    MONUMENT = "monument"
    BRIDGE = "bridge"
    HOT_SPRING = "hot_spring"
    OTHER = "other"


class FeeType(str, enum.Enum):
    ENTRY = "entry"
    CAMERA = "camera"
    PARKING = "parking"
    GUIDE = "guide"
    ACTIVITY = "activity"
    PERMIT = "permit"


class AccommodationType(str, enum.Enum):
    HOTEL = "hotel"
    HOSTEL = "hostel"
    HOMESTAY = "homestay"
    GUESTHOUSE = "guesthouse"
    RESORT = "resort"
    CAMPING = "camping"
    DHARAMSHALA = "dharamshala"


class TransportType(str, enum.Enum):
    TRAIN = "train"
    BUS = "bus"
    FLIGHT = "flight"
    CAR = "car"
    SCOOTER = "scooter"
    AUTO = "auto"
    TAXI = "taxi"
    SHARED_CAB = "shared_cab"
    FERRY = "ferry"
    WALKING = "walking"
    LOCAL_BUS = "local_bus"


class CrowdLevel(str, enum.Enum):
    VERY_LOW = "very_low"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    VERY_HIGH = "very_high"
    UNKNOWN = "unknown"


class CrowdEvidence(str, enum.Enum):
    HISTORICAL_SEASONAL = "historical_seasonal"
    EDITORIAL_ESTIMATE = "editorial_estimate"
    LIVE_DATA = "live_data"
    UNKNOWN = "unknown"


class VerificationStatus(str, enum.Enum):
    VERIFIED = "verified"
    UNVERIFIED = "unverified"
    ESTIMATED = "estimated"
    EXPIRED = "expired"


class BudgetBasis(str, enum.Enum):
    PER_PERSON = "per_person"
    TOTAL_GROUP = "total_group"


class TripStatus(str, enum.Enum):
    PREVIEW = "preview"
    SAVED = "saved"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class PriceBasis(str, enum.Enum):
    PER_PERSON = "per_person"
    PER_ROOM_PER_NIGHT = "per_room_per_night"
    PER_VEHICLE_PER_DAY = "per_vehicle_per_day"
    PER_GROUP = "per_group"
    PER_JOURNEY = "per_journey"
    PER_ACTIVITY = "per_activity"
    PER_LITER = "per_liter"


class TripItemType(str, enum.Enum):
    ATTRACTION = "attraction"
    MEAL = "meal"
    TRANSPORT = "transport"
    CHECK_IN = "check_in"
    CHECK_OUT = "check_out"
    REST = "rest"
    ACTIVITY = "activity"
    FREE_TIME = "free_time"


# ── Models ───────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), default="Traveler", nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    home_city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    preferred_budget_basis: Mapped[str] = mapped_column(String(20), default="per_person", nullable=False)
    preferred_pace: Mapped[str] = mapped_column(String(20), default="moderate", nullable=False)
    preferred_interests: Mapped[Optional[list]] = mapped_column(JSONType, nullable=True)
    google_sub: Mapped[Optional[str]] = mapped_column(String(255), unique=True, index=True, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, server_default=func.now())

    trips: Mapped[List["Trip"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    refresh_tokens: Mapped[List["RefreshToken"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(PKBigInt, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    token_hash: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    jti: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    replaced_by_jti: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="refresh_tokens")


class Destination(Base):
    __tablename__ = "destinations"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(200), unique=True, index=True, nullable=False)
    state: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    region: Mapped[Optional[str]] = mapped_column(String(100), index=True, nullable=True)
    country_code: Mapped[str] = mapped_column(String(2), default="IN", nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    destination_type: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    difficulty_level: Mapped[str] = mapped_column(String(20), default="easy", nullable=False)
    average_daily_budget_paise: Mapped[int] = mapped_column(BigInteger, default=200000, nullable=False)
    best_months: Mapped[Optional[dict]] = mapped_column(JSONType, nullable=True)
    average_recommended_days: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    seasonal_risks: Mapped[Optional[dict]] = mapped_column(JSONType, nullable=True)
    tags: Mapped[Optional[list]] = mapped_column(JSONType, nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_hidden_gem: Mapped[bool] = mapped_column(Boolean, default=False, index=True, nullable=False)
    published_status: Mapped[str] = mapped_column(
        String(20), default=PublishStatus.PUBLISHED.value, index=True, nullable=False
    )
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    last_verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, server_default=func.now())

    attractions: Mapped[List["Attraction"]] = relationship(back_populates="destination", cascade="all, delete-orphan")
    accommodations: Mapped[List["Accommodation"]] = relationship(back_populates="destination", cascade="all, delete-orphan")
    seasonal_conditions: Mapped[List["SeasonalCondition"]] = relationship(back_populates="destination", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_destinations_lat_lon", "latitude", "longitude"),
    )


class Attraction(Base):
    __tablename__ = "attractions"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    destination_id: Mapped[int] = mapped_column(PKBigInt, ForeignKey("destinations.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    category: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    typical_visit_duration_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    opening_hours: Mapped[Optional[dict]] = mapped_column(JSONType, nullable=True)
    accessibility_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    permit_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    seasonal_conditions: Mapped[Optional[dict]] = mapped_column(JSONType, nullable=True)
    is_hidden_gem: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    published_status: Mapped[str] = mapped_column(
        String(20), default=PublishStatus.PUBLISHED.value, nullable=False
    )
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    last_verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, server_default=func.now())

    destination: Mapped["Destination"] = relationship(back_populates="attractions")
    fees: Mapped[List["AttractionFee"]] = relationship(back_populates="attraction", cascade="all, delete-orphan")


class AttractionFee(Base):
    __tablename__ = "attraction_fees"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    attraction_id: Mapped[int] = mapped_column(PKBigInt, ForeignKey("attractions.id", ondelete="CASCADE"), index=True, nullable=False)
    fee_type: Mapped[str] = mapped_column(String(30), nullable=False)
    amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    applicable_group: Mapped[str] = mapped_column(String(50), default="indian_adult", nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    verification_status: Mapped[str] = mapped_column(
        String(20), default=VerificationStatus.ESTIMATED.value, nullable=False
    )
    observed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    valid_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, server_default=func.now())

    attraction: Mapped["Attraction"] = relationship(back_populates="fees")


class Accommodation(Base):
    __tablename__ = "accommodations"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    destination_id: Mapped[int] = mapped_column(PKBigInt, ForeignKey("destinations.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    accommodation_type: Mapped[str] = mapped_column(String(30), index=True, nullable=False)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    provider: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    booking_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    indicative_price_paise: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    occupancy_basis: Mapped[str] = mapped_column(String(30), default="per_room_per_night", nullable=False)
    max_guests: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    rating: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    review_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    amenities: Mapped[Optional[dict]] = mapped_column(JSONType, nullable=True)
    verification_status: Mapped[str] = mapped_column(
        String(20), default=VerificationStatus.ESTIMATED.value, nullable=False
    )
    last_verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, server_default=func.now())

    destination: Mapped["Destination"] = relationship(back_populates="accommodations")


class SeasonalCondition(Base):
    __tablename__ = "seasonal_conditions"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    destination_id: Mapped[int] = mapped_column(PKBigInt, ForeignKey("destinations.id", ondelete="CASCADE"), index=True, nullable=False)
    month: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-12
    weather_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    crowd_level: Mapped[str] = mapped_column(String(20), default=CrowdLevel.UNKNOWN.value, index=True, nullable=False)
    crowd_evidence: Mapped[str] = mapped_column(String(30), default=CrowdEvidence.UNKNOWN.value, nullable=False)
    accessibility_status: Mapped[str] = mapped_column(String(50), default="accessible", nullable=False)
    risk_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    last_verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    destination: Mapped["Destination"] = relationship(back_populates="seasonal_conditions")

    __table_args__ = (
        UniqueConstraint("destination_id", "month", name="uq_seasonal_dest_month"),
    )


class TransportOption(Base):
    __tablename__ = "transport_options"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    origin_name: Mapped[str] = mapped_column(String(200), nullable=False)
    destination_name: Mapped[str] = mapped_column(String(200), nullable=False)
    transport_type: Mapped[str] = mapped_column(String(30), index=True, nullable=False)
    provider: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    estimated_price_paise: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    price_basis: Mapped[str] = mapped_column(String(30), default=PriceBasis.PER_PERSON.value, nullable=False)
    estimated_duration_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    observed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    verification_status: Mapped[str] = mapped_column(
        String(20), default=VerificationStatus.ESTIMATED.value, nullable=False
    )

    __table_args__ = (
        Index("ix_transport_origin_dest", "origin_name", "destination_name"),
    )


class PriceObservation(Base):
    __tablename__ = "price_observations"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)
    entity_id: Mapped[int] = mapped_column(PKBigInt, nullable=False)
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    price_type: Mapped[str] = mapped_column(String(50), nullable=False)
    amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    price_basis: Mapped[str] = mapped_column(String(30), nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())
    valid_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    confidence: Mapped[str] = mapped_column(String(20), default="estimated", nullable=False)

    __table_args__ = (
        Index("ix_price_obs_entity", "entity_type", "entity_id"),
    )


class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    user_id: Mapped[Optional[int]] = mapped_column(PKBigInt, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    guest_token: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(200), default="My India Adventure", nullable=False)
    origin_name: Mapped[str] = mapped_column(String(200), nullable=False)
    origin_latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    origin_longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    destination_id: Mapped[Optional[int]] = mapped_column(PKBigInt, ForeignKey("destinations.id", ondelete="SET NULL"), nullable=True, index=True)
    start_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    end_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    duration_days: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    traveler_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    budget_amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    budget_basis: Mapped[str] = mapped_column(String(20), default=BudgetBasis.PER_PERSON.value, nullable=False)
    pace: Mapped[str] = mapped_column(String(20), default="moderate", nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    travel_preferences: Mapped[Optional[dict]] = mapped_column(JSONType, nullable=True)
    itinerary_data: Mapped[Optional[dict]] = mapped_column(JSONType, nullable=True)
    itinerary_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    sync_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    client_trip_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    is_shared: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    share_token: Mapped[Optional[str]] = mapped_column(String(64), unique=True, index=True, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default=TripStatus.SAVED.value, index=True, nullable=False)
    total_estimated_cost_paise: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, server_default=func.now())

    user: Mapped[Optional["User"]] = relationship(back_populates="trips")
    days: Mapped[List["TripDay"]] = relationship(back_populates="trip", cascade="all, delete-orphan", order_by="TripDay.day_number")
    expenses: Mapped[List["TripExpense"]] = relationship(back_populates="trip", cascade="all, delete-orphan")
    checklist_items: Mapped[List["TripChecklistItem"]] = relationship(back_populates="trip", cascade="all, delete-orphan")


class TripDay(Base):
    __tablename__ = "trip_days"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    trip_id: Mapped[int] = mapped_column(PKBigInt, ForeignKey("trips.id", ondelete="CASCADE"), index=True, nullable=False)
    day_number: Mapped[int] = mapped_column(Integer, nullable=False)
    date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    title: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    estimated_daily_cost_paise: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    trip: Mapped["Trip"] = relationship(back_populates="days")
    items: Mapped[List["TripItem"]] = relationship(back_populates="trip_day", cascade="all, delete-orphan", order_by="TripItem.sequence_number")


class TripItem(Base):
    __tablename__ = "trip_items"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    trip_day_id: Mapped[int] = mapped_column(PKBigInt, ForeignKey("trip_days.id", ondelete="CASCADE"), index=True, nullable=False)
    attraction_id: Mapped[Optional[int]] = mapped_column(PKBigInt, ForeignKey("attractions.id", ondelete="SET NULL"), nullable=True)
    item_type: Mapped[str] = mapped_column(String(30), nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    start_time: Mapped[Optional[str]] = mapped_column(String(5), nullable=True)
    end_time: Mapped[Optional[str]] = mapped_column(String(5), nullable=True)
    visit_duration_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    estimated_cost_paise: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    cost_basis: Mapped[str] = mapped_column(String(30), default=PriceBasis.PER_PERSON.value, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    transport_to_next_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_important: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    sequence_number: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    trip_day: Mapped["TripDay"] = relationship(back_populates="items")


class TripExpense(Base):
    __tablename__ = "trip_expenses"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    trip_id: Mapped[int] = mapped_column(PKBigInt, ForeignKey("trips.id", ondelete="CASCADE"), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    paid_by: Mapped[str] = mapped_column(String(100), default="Self", nullable=False)
    split_among_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_shared: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    incurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())

    trip: Mapped["Trip"] = relationship(back_populates="expenses")


class TripChecklistItem(Base):
    __tablename__ = "trip_checklist_items"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    trip_id: Mapped[int] = mapped_column(PKBigInt, ForeignKey("trips.id", ondelete="CASCADE"), index=True, nullable=False)
    checklist_type: Mapped[str] = mapped_column(String(30), default="packing", index=True, nullable=False)  # packing | preparation
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(50), default="general", nullable=False)
    is_checked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())

    trip: Mapped["Trip"] = relationship(back_populates="checklist_items")


class Feedback(Base):
    __tablename__ = "feedback"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    user_id: Mapped[Optional[int]] = mapped_column(PKBigInt, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    trip_id: Mapped[Optional[int]] = mapped_column(PKBigInt, ForeignKey("trips.id", ondelete="SET NULL"), nullable=True, index=True)
    item_id: Mapped[Optional[int]] = mapped_column(PKBigInt, nullable=True)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    feedback_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    actual_cost_paise: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())


class BookingClick(Base):
    __tablename__ = "booking_clicks"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    user_id: Mapped[Optional[int]] = mapped_column(PKBigInt, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    trip_id: Mapped[Optional[int]] = mapped_column(PKBigInt, ForeignKey("trips.id", ondelete="SET NULL"), nullable=True, index=True)
    destination_id: Mapped[Optional[int]] = mapped_column(PKBigInt, ForeignKey("destinations.id", ondelete="SET NULL"), nullable=True, index=True)
    item_id: Mapped[Optional[int]] = mapped_column(PKBigInt, nullable=True)
    provider: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    destination_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    attribution_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    clicked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())
