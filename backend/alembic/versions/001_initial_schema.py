"""Initial TripWise AI Schema.

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-10-26 20:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── Users ──
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('display_name', sa.String(100), server_default='Traveler', nullable=False),
        sa.Column('preferred_language', sa.String(10), server_default='en', nullable=False),
        sa.Column('home_city', sa.String(100), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )

    # ── Destinations ──
    op.create_table(
        'destinations',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('slug', sa.String(100), nullable=False, unique=True),
        sa.Column('state', sa.String(100), nullable=False),
        sa.Column('region', sa.String(100), nullable=True),
        sa.Column('country_code', sa.String(2), server_default='IN', nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('destination_type', sa.String(50), nullable=False),
        sa.Column('status', sa.String(20), server_default='published', nullable=False),
        sa.Column('best_months', sa.JSON(), nullable=True),
        sa.Column('average_recommended_days', sa.Integer(), server_default='3', nullable=False),
        sa.Column('seasonal_risks', sa.JSON(), nullable=True),
        sa.Column('tags', sa.JSON(), nullable=True),
        sa.Column('is_hidden_gem', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('image_url', sa.String(500), nullable=True),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('last_verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )
    op.create_index('ix_destinations_state', 'destinations', ['state'])
    op.create_index('ix_destinations_type', 'destinations', ['destination_type'])
    op.create_index('ix_destinations_hidden_gem', 'destinations', ['is_hidden_gem'])

    # ── Attractions ──
    op.create_table(
        'attractions',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('destination_id', sa.Integer(), sa.ForeignKey('destinations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('name', sa.String(150), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('category', sa.String(50), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('typical_visit_duration_minutes', sa.Integer(), server_default='90', nullable=False),
        sa.Column('opening_hours', sa.JSON(), nullable=True),
        sa.Column('seasonal_closures', sa.JSON(), nullable=True),
        sa.Column('permit_required', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('is_hidden_gem', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('status', sa.String(20), server_default='published', nullable=False),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('last_verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )

    # ── Attraction Fees ──
    op.create_table(
        'attraction_fees',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('attraction_id', sa.Integer(), sa.ForeignKey('attractions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('fee_type', sa.String(50), nullable=False),
        sa.Column('amount_paise', sa.BigInteger(), nullable=False),
        sa.Column('currency', sa.String(3), server_default='INR', nullable=False),
        sa.Column('applicable_group', sa.String(50), server_default='indian_adult', nullable=False),
        sa.Column('verification_status', sa.String(30), server_default='estimated', nullable=False),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )

    # ── Accommodations ──
    op.create_table(
        'accommodations',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('destination_id', sa.Integer(), sa.ForeignKey('destinations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('name', sa.String(150), nullable=False),
        sa.Column('accommodation_type', sa.String(50), nullable=False),
        sa.Column('indicative_price_paise', sa.BigInteger(), nullable=False),
        sa.Column('occupancy_basis', sa.String(50), server_default='per_room_per_night', nullable=False),
        sa.Column('max_guests', sa.Integer(), server_default='2', nullable=False),
        sa.Column('verification_status', sa.String(30), server_default='estimated', nullable=False),
        sa.Column('booking_url', sa.String(500), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )

    # ── Trips ──
    op.create_table(
        'trips',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('title', sa.String(150), nullable=False),
        sa.Column('origin_name', sa.String(100), nullable=False),
        sa.Column('destination_id', sa.Integer(), sa.ForeignKey('destinations.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=True),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('duration_days', sa.Integer(), nullable=False),
        sa.Column('traveler_count', sa.Integer(), server_default='1', nullable=False),
        sa.Column('budget_amount_paise', sa.BigInteger(), nullable=False),
        sa.Column('budget_basis', sa.String(30), server_default='per_person', nullable=False),
        sa.Column('pace', sa.String(30), server_default='moderate', nullable=False),
        sa.Column('status', sa.String(30), server_default='saved', nullable=False),
        sa.Column('total_estimated_cost_paise', sa.BigInteger(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )

    # ── Feedback ──
    op.create_table(
        'feedback',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('trip_id', sa.Integer(), sa.ForeignKey('trips.id', ondelete='SET NULL'), nullable=True),
        sa.Column('rating', sa.Integer(), nullable=False),
        sa.Column('feedback_reason', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )

    # ── Booking Clicks ──
    op.create_table(
        'booking_clicks',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('provider', sa.String(100), nullable=False),
        sa.Column('destination_url', sa.String(500), nullable=False),
        sa.Column('attribution_id', sa.String(100), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )


def downgrade() -> None:
    op.drop_table('booking_clicks')
    op.drop_table('feedback')
    op.drop_table('trips')
    op.drop_table('accommodations')
    op.drop_table('attraction_fees')
    op.drop_table('attractions')
    op.drop_table('destinations')
    op.drop_table('users')
