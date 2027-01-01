# TripWise AI — Database Schema

## Overview
All monetary amounts are stored strictly as **integer paise** (1 INR = 100 paise). Models use dialect-safe column variants (`BigInteger().with_variant(Integer(), "sqlite")` and `JSON().with_variant(JSONB(), "postgresql")`) so production runs on **PostgreSQL + PostGIS** while dev/tests work seamlessly on **SQLite (`aiosqlite`)**.

## Tables (16 ORM Models)
1. `users` — Accounts, bcrypt password hashes, Google `google_sub`, profile & travel preferences (`home_city`, `preferred_budget_basis`, `preferred_pace`, `preferred_interests`).
2. `refresh_tokens` — SHA-256-hashed opaque refresh tokens, `jti`, expiration, revocation timestamp, `replaced_by_jti`.
3. `destinations` — Curated Indian destinations (52 seeded across 6 regions) with coordinates (indexed), `destination_type`, `difficulty_level`, `average_daily_budget_paise`, `best_months`, `average_recommended_days`, `seasonal_risks`, `tags`, `is_hidden_gem`, `published_status`, `source_url`, `last_verified_at`.
4. `attractions` — Points of interest with coordinates, duration, opening hours, permit flag, verification timestamp.
5. `attraction_fees` — Entry/camera/parking/permit fees in paise with `verification_status`, `notes`, `observed_at`, `valid_until`.
6. `accommodations` — Budget stays with `indicative_price_paise`, `occupancy_basis`, `max_guests`, `booking_url`, `verification_status`.
7. `seasonal_conditions` — Monthly weather summary, crowd level, crowd evidence, accessibility status, risk notes (unique per `destination_id, month`).
8. `transport_options` — Origin-to-destination transport modes, estimated paise prices, duration, verification status.
9. `price_observations` — Timestamped historical price observations.
10. `trips` — Saved trips with `user_id`, `guest_token`, `title`, `pace`, `budget_amount_paise`, `budget_basis`, `itinerary_data`, `sync_version`, `client_trip_id`, `is_shared`, `share_token`.
11. `trip_days` — Normalized day rows per trip.
12. `trip_items` — Normalized scheduled stops & meals with `is_important` flag.
13. `trip_expenses` — Recorded actual expenses with `paid_by`, `split_among_count`, `is_shared`.
14. `trip_checklist_items` — Packing and preparation checklist items.
15. `feedback` — Persisted user ratings and optional `actual_cost_paise`.
16. `booking_clicks` — Persisted outbound partner attribution clicks (`provider`, `destination_url`, `trip_id`, `destination_id`, `clicked_at`).

## Migrations
- `backend/alembic/versions/001_initial_schema.py` — Initial schema.
- `backend/alembic/versions/002_production_schema.py` — Aligns drift and adds `refresh_tokens`, `seasonal_conditions`, `transport_options`, `price_observations`, `trip_days`, `trip_items`, `trip_expenses`, `trip_checklist_items`, and sync/sharing fields.

## Seeding
Run `python scripts/seed_db.py` (idempotent; inserts 52 curated destinations across North, South, Northeast, West, Central, and East India).

## Android Room Database (v2)
Entities: `saved_trips` (with `clientTripId`, `serverTripId`, `syncStatus`, `syncVersion`), `cached_destinations`, `cached_attractions`, `pending_sync_ops`, `local_expenses`, `local_checklists`. Includes explicit `MIGRATION_1_2`.
