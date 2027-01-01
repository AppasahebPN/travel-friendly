"""Production schema alignment & new tables.

Revision ID: 002_production_schema
Revises: 001_initial_schema
Create Date: 2026-12-30 23:30:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "002_production_schema"
down_revision: Union[str, None] = "001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Align existing users columns
    op.add_column("users", sa.Column("preferred_budget_basis", sa.String(20), server_default="per_person", nullable=False))
    op.add_column("users", sa.Column("preferred_pace", sa.String(20), server_default="moderate", nullable=False))
    op.add_column("users", sa.Column("preferred_interests", sa.JSON(), nullable=True))
    op.add_column("users", sa.Column("google_sub", sa.String(255), nullable=True, unique=True))

    # Refresh tokens
    op.create_table(
        "refresh_tokens",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("token_hash", sa.String(128), nullable=False, unique=True),
        sa.Column("jti", sa.String(64), nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("replaced_by_jti", sa.String(64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_refresh_tokens_user_id", "refresh_tokens", ["user_id"])

    # Align destinations
    op.alter_column("destinations", "status", new_column_name="published_status")
    op.add_column("destinations", sa.Column("difficulty_level", sa.String(20), server_default="easy", nullable=False))
    op.add_column("destinations", sa.Column("average_daily_budget_paise", sa.BigInteger(), server_default="200000", nullable=False))
    op.create_index("ix_destinations_region", "destinations", ["region"])
    op.create_index("ix_destinations_lat_lon", "destinations", ["latitude", "longitude"])

    # Align attractions
    op.alter_column("attractions", "status", new_column_name="published_status")
    op.alter_column("attractions", "seasonal_closures", new_column_name="seasonal_conditions")
    op.add_column("attractions", sa.Column("accessibility_notes", sa.Text(), nullable=True))

    # Align attraction_fees
    op.add_column("attraction_fees", sa.Column("observed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("attraction_fees", sa.Column("valid_until", sa.DateTime(timezone=True), nullable=True))
    op.add_column("attraction_fees", sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False))

    # Align accommodations
    op.add_column("accommodations", sa.Column("latitude", sa.Float(), nullable=True))
    op.add_column("accommodations", sa.Column("longitude", sa.Float(), nullable=True))
    op.add_column("accommodations", sa.Column("provider", sa.String(100), nullable=True))
    op.add_column("accommodations", sa.Column("source_url", sa.String(500), nullable=True))
    op.add_column("accommodations", sa.Column("currency", sa.String(3), server_default="INR", nullable=False))
    op.add_column("accommodations", sa.Column("rating", sa.Float(), nullable=True))
    op.add_column("accommodations", sa.Column("review_count", sa.Integer(), nullable=True))
    op.add_column("accommodations", sa.Column("amenities", sa.JSON(), nullable=True))
    op.add_column("accommodations", sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("accommodations", sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False))

    # Seasonal conditions
    op.create_table(
        "seasonal_conditions",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("destination_id", sa.BigInteger(), sa.ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("month", sa.Integer(), nullable=False),
        sa.Column("weather_summary", sa.Text(), server_default="", nullable=False),
        sa.Column("crowd_level", sa.String(20), server_default="unknown", nullable=False),
        sa.Column("crowd_evidence", sa.String(30), server_default="unknown", nullable=False),
        sa.Column("accessibility_status", sa.String(50), server_default="accessible", nullable=False),
        sa.Column("risk_notes", sa.Text(), nullable=True),
        sa.Column("source_url", sa.String(500), nullable=True),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("destination_id", "month", name="uq_seasonal_dest_month"),
    )

    # Transport options
    op.create_table(
        "transport_options",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("origin_name", sa.String(200), nullable=False),
        sa.Column("destination_name", sa.String(200), nullable=False),
        sa.Column("transport_type", sa.String(30), nullable=False),
        sa.Column("provider", sa.String(100), nullable=True),
        sa.Column("estimated_price_paise", sa.BigInteger(), nullable=True),
        sa.Column("currency", sa.String(3), server_default="INR", nullable=False),
        sa.Column("price_basis", sa.String(30), server_default="per_person", nullable=False),
        sa.Column("estimated_duration_minutes", sa.Integer(), nullable=True),
        sa.Column("source_url", sa.String(500), nullable=True),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("verification_status", sa.String(20), server_default="estimated", nullable=False),
    )
    op.create_index("ix_transport_origin_dest", "transport_options", ["origin_name", "destination_name"])

    # Price observations
    op.create_table(
        "price_observations",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("entity_type", sa.String(50), nullable=False),
        sa.Column("entity_id", sa.BigInteger(), nullable=False),
        sa.Column("provider", sa.String(100), nullable=False),
        sa.Column("price_type", sa.String(50), nullable=False),
        sa.Column("amount_paise", sa.BigInteger(), nullable=False),
        sa.Column("currency", sa.String(3), server_default="INR", nullable=False),
        sa.Column("price_basis", sa.String(30), nullable=False),
        sa.Column("source_url", sa.String(500), nullable=True),
        sa.Column("observed_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("valid_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("confidence", sa.String(20), server_default="estimated", nullable=False),
    )
    op.create_index("ix_price_obs_entity", "price_observations", ["entity_type", "entity_id"])

    # Align trips
    op.add_column("trips", sa.Column("guest_token", sa.String(64), nullable=True))
    op.add_column("trips", sa.Column("origin_latitude", sa.Float(), nullable=True))
    op.add_column("trips", sa.Column("origin_longitude", sa.Float(), nullable=True))
    op.add_column("trips", sa.Column("currency", sa.String(3), server_default="INR", nullable=False))
    op.add_column("trips", sa.Column("travel_preferences", sa.JSON(), nullable=True))
    op.add_column("trips", sa.Column("itinerary_data", sa.JSON(), nullable=True))
    op.add_column("trips", sa.Column("itinerary_version", sa.Integer(), server_default="1", nullable=False))
    op.add_column("trips", sa.Column("sync_version", sa.Integer(), server_default="1", nullable=False))
    op.add_column("trips", sa.Column("client_trip_id", sa.String(64), nullable=True))
    op.add_column("trips", sa.Column("is_shared", sa.Boolean(), server_default="false", nullable=False))
    op.add_column("trips", sa.Column("share_token", sa.String(64), nullable=True, unique=True))

    # Trip days & items
    op.create_table(
        "trip_days",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("trip_id", sa.BigInteger(), sa.ForeignKey("trips.id", ondelete="CASCADE"), nullable=False),
        sa.Column("day_number", sa.Integer(), nullable=False),
        sa.Column("date", sa.Date(), nullable=True),
        sa.Column("title", sa.String(200), nullable=True),
        sa.Column("estimated_daily_cost_paise", sa.BigInteger(), server_default="0", nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
    )
    op.create_table(
        "trip_items",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("trip_day_id", sa.BigInteger(), sa.ForeignKey("trip_days.id", ondelete="CASCADE"), nullable=False),
        sa.Column("attraction_id", sa.BigInteger(), sa.ForeignKey("attractions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("item_type", sa.String(30), nullable=False),
        sa.Column("title", sa.String(300), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("start_time", sa.String(5), nullable=True),
        sa.Column("end_time", sa.String(5), nullable=True),
        sa.Column("visit_duration_minutes", sa.Integer(), server_default="60", nullable=False),
        sa.Column("estimated_cost_paise", sa.BigInteger(), server_default="0", nullable=False),
        sa.Column("cost_basis", sa.String(30), server_default="per_person", nullable=False),
        sa.Column("currency", sa.String(3), server_default="INR", nullable=False),
        sa.Column("transport_to_next_minutes", sa.Integer(), nullable=True),
        sa.Column("is_important", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("sequence_number", sa.Integer(), server_default="0", nullable=False),
    )

    # Expenses & checklists
    op.create_table(
        "trip_expenses",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("trip_id", sa.BigInteger(), sa.ForeignKey("trips.id", ondelete="CASCADE"), nullable=False),
        sa.Column("category", sa.String(50), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("amount_paise", sa.BigInteger(), nullable=False),
        sa.Column("currency", sa.String(3), server_default="INR", nullable=False),
        sa.Column("paid_by", sa.String(100), server_default="Self", nullable=False),
        sa.Column("split_among_count", sa.Integer(), server_default="1", nullable=False),
        sa.Column("is_shared", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("incurred_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_table(
        "trip_checklist_items",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("trip_id", sa.BigInteger(), sa.ForeignKey("trips.id", ondelete="CASCADE"), nullable=False),
        sa.Column("checklist_type", sa.String(30), server_default="packing", nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("category", sa.String(50), server_default="general", nullable=False),
        sa.Column("is_checked", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # Align feedback & booking_clicks
    op.add_column("feedback", sa.Column("item_id", sa.BigInteger(), nullable=True))
    op.add_column("feedback", sa.Column("actual_cost_paise", sa.BigInteger(), nullable=True))
    op.add_column("booking_clicks", sa.Column("trip_id", sa.BigInteger(), sa.ForeignKey("trips.id", ondelete="SET NULL"), nullable=True))
    op.add_column("booking_clicks", sa.Column("destination_id", sa.BigInteger(), sa.ForeignKey("destinations.id", ondelete="SET NULL"), nullable=True))
    op.add_column("booking_clicks", sa.Column("item_id", sa.BigInteger(), nullable=True))
    op.alter_column("booking_clicks", "created_at", new_column_name="clicked_at")


def downgrade() -> None:
    op.drop_table("trip_checklist_items")
    op.drop_table("trip_expenses")
    op.drop_table("trip_items")
    op.drop_table("trip_days")
    op.drop_table("price_observations")
    op.drop_table("transport_options")
    op.drop_table("seasonal_conditions")
    op.drop_table("refresh_tokens")
