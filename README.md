# TripWise AI — Explore More. Spend Less. 🇮🇳

> A budget-focused AI travel planning platform built for Indian travelers.
> Pairs a native **Android (Kotlin + Jetpack Compose + Material 3)** client with a database-backed **Python FastAPI** backend, deterministic integer-paise budgeting, rule-based destination ranking, Haversine itinerary optimization, Open-Meteo weather, OpenStreetMap links, and configurable Gemini/OpenAI/offline AI providers.

---

## Highlights

- **Native Android App (Jetpack Compose & Material 3):** **17 Compose screen files** covering **18 navigation routes** (`Splash` and `Onboarding` share `SplashScreen.kt`; includes Explore Destinations, Destination Comparison, Expense Tracker, AI Travel Assistant, and Interactive Trip Map), light & dark themes, offline Room v3 cache, and WorkManager background sync.
- **Database-Backed FastAPI Backend:** SQLAlchemy 2 async repositories covering destinations, attractions, fees, accommodations, seasonal conditions, transport options, price observations, saved trips, days/items, expenses, checklists, feedback, booking clicks, users, and refresh tokens. Works on **PostgreSQL + PostGIS** in production and **SQLite (`aiosqlite`)** for zero-setup dev/tests.
- **52 Curated Indian Destinations:** Spanning North, South, Northeast, West, Central, and East India with search, filtering, pagination, nearby radius queries, and side-by-side comparison. All indicative prices are explicitly labeled `estimated`.
- **Authentication & Authorization:** Guest browsing supported alongside email/password registration & login (bcrypt), JWT access tokens, SHA-256-hashed rotating refresh tokens with reuse revocation, Google Sign-In verification endpoint (`GOOGLE_OAUTH_CLIENT_ID`), profile management, account deletion, and private trip ownership isolation.
- **Deterministic Budget Engine:** Strictly integer **paise** (1/100 INR) with shared room/vehicle splits, group vs per-person budgets, Budget Optimizer (preserves user-marked important activities), actual-vs-estimated tracking, alerts, and group settlement split.
- **Itinerary Optimization Engine:** Haversine geographic clustering, terrain-aware travel speeds (hills vs plains), pace limits, `regenerate-day` (preserves other days), `optimize-route`, and weather-aware rain advisories.
- **Provider-Abstracted AI Planner:** Separate `mock` (offline deterministic), `gemini` (Google Gemini REST), and `openai` (OpenAI REST) providers with timeouts, retries, strict Pydantic validation, and deterministic fallback. **The LLM is never authoritative for monetary calculations.**
- **External Integrations:** Open-Meteo live weather with TTL caching and seasonal climate fallback, OpenStreetMap marker/navigation URLs, and persistent outbound partner click attribution (IRCTC, RedBus, Skyscanner, Hostelworld/Zostel, Booking.com, MakeMyTrip) with affiliate disclosures.

---

## 17 Android Screen Files (18 Navigation Routes)

1. `SplashScreen.kt` — **Splash** (`splash`) & **Onboarding** (`onboarding`) routes (2 routes in 1 file)
2. `HomeScreen.kt` — **Home** (`home`)
3. `ExploreDestinationsScreen.kt` — **Explore Destinations** (`explore`) — search, filters, hidden gems, list & coordinate map, compare picker
4. `DestinationComparisonScreen.kt` — **Destination Comparison** (`comparison/{ids}`) — side-by-side 2–3 destination comparison
5. `PreferencesScreen.kt` — **Trip Preferences** (`preferences`)
6. `RecommendationsScreen.kt` — **Destination Matches** (`recommendations`)
7. `DestinationDetailScreen.kt` — **Destination Details** (`destination_detail/{destinationId}`)
8. `ItineraryScreen.kt` — **Generated Itinerary** (`itinerary/{destinationId}`)
9. `BudgetDashboardScreen.kt` — **Budget Dashboard** (`budget_dashboard/{destinationId}`)
10. `ExpenseTrackerScreen.kt` — **Expense Tracker** (`expense_tracker/{destinationId}/{tripLocalId}`) — offline-first Room v3 + sync
11. `AIAssistantScreen.kt` — **AI Travel Assistant** (`ai_assistant/{destinationId}`) — conversational Q&A + disclaimers
12. `TripMapScreen.kt` — **Interactive Trip Map** (`trip_map/{destinationId}`) — attractions, stays, itinerary route & OSM links
13. `TransportComparisonScreen.kt` — **Transit Comparison** (`transport_comparison/{destinationId}`)
14. `AccommodationScreen.kt` — **Accommodation** (`accommodation/{destinationId}`)
15. `HiddenGemsScreen.kt` — **Hidden Gems** (`hidden_gems`)
16. `SavedTripsScreen.kt` — **Saved Trips** (`saved_trips`)
17. `ProfileScreen.kt` — **Profile** (`profile`) — auth sign-in/register/logout & offline cache reset

---

## Project Structure

```text
travel_frnd/
├── android/                               # Native Android app (Kotlin, Compose, Material 3, Room v2, WorkManager)
│   ├── app/src/main/java/com/tripwise/ai/
│   │   ├── components/                    # Reusable Compose components & badges
│   │   ├── data/
│   │   │   ├── local/                     # Room v2 (AppDatabase, TripDao, TripEntity), TokenManager
│   │   │   ├── model/                     # DTOs (Destination, Trip, Itinerary, Extra, FeatureModels)
│   │   │   ├── remote/                    # NetworkClient (auth interceptor), TripWiseApiService
│   │   │   ├── repository/                # Offline-first TripRepository
│   │   │   └── sync/                      # TripSyncWorker (WorkManager background sync)
│   │   ├── navigation/                    # NavGraph.kt, Screen.kt (13 routes)
│   │   ├── theme/                         # Material 3 light & dark themes
│   │   └── ui/                            # 12 screen files & 8 MVVM ViewModels
│   ├── app/src/main/res/xml/              # network_security_config.xml
│   └── app/src/test/                      # Android unit tests
├── backend/                               # Python FastAPI backend
│   ├── alembic/versions/                  # 001_initial_schema.py, 002_production_schema.py
│   ├── app/
│   │   ├── api/                           # routes.py (/v1), auth_routes.py (/v1/auth, /v1/users)
│   │   ├── budgeting/engine.py            # Deterministic integer-paise budget & optimizer engine
│   │   ├── core/                          # config.py, database.py, security.py
│   │   ├── integrations/
│   │   │   ├── ai/                        # base.py, mock_provider.py, gemini_provider.py, openai_provider.py
│   │   │   ├── ai_planner.py              # Env-configured AIPlannerService + fallback
│   │   │   ├── booking.py                 # Partner deep links & disclosures
│   │   │   ├── maps.py                    # OpenStreetMap markers & directions
│   │   │   └── weather.py                 # Open-Meteo live weather + TTL cache + fallback
│   │   ├── itinerary/engine.py            # Haversine clustering, route optimize, day regen
│   │   ├── models/models.py               # 16 dialect-safe SQLAlchemy ORM models
│   │   ├── recommendation/engine.py       # Weighted rule-based ranking engine
│   │   ├── repositories/                  # destination, trip, user async repositories
│   │   ├── schemas/schemas.py             # Pydantic v2 schemas
│   │   ├── services/                      # auth_service, trip_service_db, seeder, seed_data (+extended)
│   │   └── main.py                        # Lifespan, CORS, rate limit, security headers, logging
│   ├── tests/                             # Automated pytest suite
│   └── Dockerfile                         # Non-root production container with healthcheck
├── .github/workflows/ci.yml               # Backend pytest + Android unit tests/build/lint
├── docs/                                  # ARCHITECTURE, DATABASE, API, SETUP, DEPLOYMENT
├── infrastructure/docker-compose.yml      # Local PostGIS 16 + Redis 7
├── scripts/seed_db.py                     # Idempotent CLI seeder (52 destinations)
└── .env.example
```

---

## Quick Start

### Backend
```bash
cd backend
python -m pip install -r requirements.txt
# Local zero-setup run uses sqlite+aiosqlite:///./tripwise.db by default and auto-seeds 52 destinations
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
API docs: `http://localhost:8000/docs`

Run backend tests:
```bash
cd backend
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -p pytest_asyncio.plugin tests -v
```
(PowerShell: `$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'; python -m pytest -p pytest_asyncio.plugin tests -v`)

### Android
Open `android/` in Android Studio or run:
```bash
cd android
./gradlew testDebugUnitTest assembleDebug
```

---

## Honest Notes on External Dependencies
- **Live PostgreSQL/PostGIS:** Production migration (`002_production_schema.py`) and Docker Compose are included; local dev/tests run cleanly on SQLite (`aiosqlite`) when `asyncpg`/Postgres is unavailable.
- **Live AI APIs (`gemini`, `openai`):** REST providers are implemented and tested via `httpx.MockTransport`. Without `GEMINI_API_KEY` or `OPENAI_API_KEY`, the server safely uses the offline deterministic planner.
- **Google Sign-In:** Implemented via Google's `tokeninfo` endpoint; requires `GOOGLE_OAUTH_CLIENT_ID` (returns `503` cleanly when unconfigured).
- **Android UI Screens:** Existing 12 screen files are preserved; new backend features (AI Q&A, OSM map links, expenses, checklists, offline sync queue, auth tokens) are wired through the Android data layer, Room v2, Retrofit, and WorkManager.
