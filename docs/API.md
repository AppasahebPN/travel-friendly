# TripWise AI — REST API Documentation (v1)

Base URL: `http://localhost:8000/v1` (Android Emulator: `http://10.0.2.2:8000/v1/`)
Swagger UI: `http://localhost:8000/docs`

---

## 1. Health & Configuration
- `GET /v1/health` — Returns service version, `demo_mode`, and live database check (`SELECT 1` -> `connected` | `unavailable`).
- `GET /v1/config` — App defaults, origin cities, budget bases, paces, currency, legal disclaimer.

## 2. Authentication & User Management
- `POST /v1/auth/register` — Register with email/password/display_name; returns access + refresh tokens.
- `POST /v1/auth/login` — Authenticate and receive access + refresh tokens.
- `POST /v1/auth/google` — Verify Google Sign-In ID token (`GOOGLE_OAUTH_CLIENT_ID` required; returns `503` if unconfigured).
- `POST /v1/auth/refresh` — Rotate refresh token (detects reuse and revokes all user tokens).
- `POST /v1/auth/logout` — Revoke refresh token (or all tokens for authenticated user).
- `GET /v1/users/me` — Get authenticated user profile & preferences.
- `PATCH /v1/users/me` — Update display name, language, home city, preferred budget basis, pace, interests.
- `DELETE /v1/users/me` — Delete authenticated account and cascade private data.

Guest browsing remains fully supported for discovery, previews, budget estimation, itinerary generation, and guest trips.

## 3. Destinations
- `GET /v1/destinations` — Filter by `region`, `state`, `destination_type`, `interest`, `is_hidden_gem`, `search`, `max_budget_per_day_paise`, `max_duration_days`, `season_month`, `crowd_level`, `difficulty_level`, `sort_by`, `limit`, `offset`.
- `GET /v1/destinations/search` — Paginated envelope (`items`, `total`, `limit`, `offset`).
- `GET /v1/destinations/nearby?latitude=&longitude=&radius_km=&limit=` — Haversine radius search.
- `GET /v1/destinations/compare?ids=1,2,3` — Side-by-side comparison of 2–4 destinations.
- `GET /v1/destinations/{id}` — Full destination detail with attractions, fees, stays, seasonal conditions.
- `GET /v1/destinations/{id}/attractions`
- `GET /v1/destinations/{id}/accommodations`
- `GET /v1/destinations/{id}/weather` — Live Open-Meteo (cached) or seasonal climate model fallback.
- `GET /v1/destinations/{id}/map` — OpenStreetMap markers, distances, and navigation URLs.
- `GET /v1/destinations/{id}/transport?origin_city=` — Transport options with partner deep links.

## 4. Trip Planning, Budget Optimizer, Itinerary & AI
- `POST /v1/trips/preview` — Ranked destination recommendations from DB.
- `POST /v1/trips/generate` — Day-by-day clustered itinerary + weather-aware advisories.
- `POST /v1/trips/{destination_id}/budget` — Deterministic integer-paise budget breakdown.
- `POST /v1/trips/{destination_id}/budget/optimize` — Cost-saving options preserving `important_labels`.
- `POST /v1/trips/{destination_id}/itinerary/regenerate-day` — Regenerate one day while keeping other days intact.
- `POST /v1/trips/{destination_id}/itinerary/optimize-route` — Nearest-neighbor Haversine reordering for a day.
- `POST /v1/trips/{destination_id}/ai-assist` — Structured AI explanation, tips, alternatives, packing suggestions.
- `POST /v1/trips/{destination_id}/ai-ask` — Natural-language Q&A grounded in deterministic budget totals.

## 5. Saved Trips, Sharing, Expenses, Checklists & Offline Sync
Guest clients generate 32 random bytes once per installation and securely store the
64 lowercase hexadecimal characters. Send this secret in the `X-Guest-Key` header
over HTTPS for all saved trip, sync, expense and checklist requests. Never put it
in URLs or logs. Authenticated requests use the bearer identity instead. Old guest
records without verified ownership cannot be claimed by ID. Share links remain read-only.

- `POST /v1/trips` — Persist trip (supports `client_trip_id` deduplication).
- `GET /v1/trips` — List authenticated user's trips (or trips belonging to this guest key).
- `GET /v1/trips/{id}` — Read trip (enforces ownership; returns `403` for other users' private trips).
- `PATCH /v1/trips/{id}` — Update trip (supports optimistic `expected_sync_version` -> `409` on conflict).
- `DELETE /v1/trips/{id}` — Delete trip (ownership enforced).
- `POST /v1/trips/{id}/share` — Generate share token.
- `GET /v1/trips/shared/{share_token}` — Read-only shared trip view.
- `POST /v1/trips/sync` — Batch idempotent offline sync (`synced`, `updated`, `deleted`, `conflict`).
- `POST /v1/trips/{id}/expenses` | `GET /v1/trips/{id}/expenses` | `DELETE /v1/trips/{id}/expenses/{expense_id}` — Actual expense tracking, variance vs estimate, group settlement balances.
- `POST /v1/trips/{id}/checklists` | `GET /v1/trips/{id}/checklists` | `PATCH /v1/trips/{id}/checklists/{item_id}` | `DELETE /v1/trips/{id}/checklists/{item_id}` — Packing & preparation checklists.

## 6. Feedback & Booking Attribution (Persisted)
- `POST /v1/feedback` — Persists rating, reason, optional `actual_cost`, `trip_id`, `user_id`.
- `POST /v1/booking-clicks` — Persists outbound partner click with affiliate disclosure.
