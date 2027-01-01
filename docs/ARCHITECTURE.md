# TripWise AI — System Architecture

## Overview
TripWise AI is a modular monolith pairing a **native Android client (Kotlin + Jetpack Compose + Material 3)** with a **Python FastAPI backend** backed by SQLAlchemy 2 async repositories.

```mermaid
graph TD
    subgraph Android ["Android Client (Kotlin + Compose)"]
        UI["12 Screen Files (13 Routes)"]
        VM["8 MVVM ViewModels (StateFlow)"]
        Repo["TripRepository (Offline-First)"]
        Room[("Room SQLite v2 + Sync Queue")]
        WM["TripSyncWorker (WorkManager)"]
        Retro["Retrofit2 + Auth Interceptor"]
        UI --> VM
        VM --> Repo
        Repo --> Room
        Repo --> Retro
        WM --> Room
        WM --> Retro
    end

    subgraph Backend ["FastAPI Backend"]
        MW["CORS + Rate Limit + Security Headers + Logging"]
        API["/v1 REST + /v1/auth + /v1/users"]
        Services["TripServiceDB + AuthService"]
        Repos["Destination / Trip / User Repositories"]
        Engines["Budget + Recommendation + Itinerary Engines"]
        AI["AIPlannerService (Mock / Gemini / OpenAI)"]
        Ext["Open-Meteo Weather + OSM Maps + Booking Links"]
        MW --> API --> Services
        Services --> Repos
        Services --> Engines
        Services --> AI
        Services --> Ext
    end

    subgraph Storage ["Persistence"]
        DB[("PostgreSQL + PostGIS (or SQLite for dev/tests)")]
        Redis[("Redis (optional cache/rate-limit)")]
    end

    Retro -->|HTTPS / JSON| MW
    Repos --> DB
```

## Key Principles
1. **Deterministic Monetary Truth:** Every cost, room split, vehicle split, contingency, actual-vs-estimated variance, optimization saving, and group settlement balance is computed in integer **paise** (1/100 INR). The LLM never calculates or overrides totals.
2. **Real Repository Persistence:** API routes never call in-memory demo dicts. All destinations, attractions, fees, stays, seasonal conditions, transport routes, saved trips, expenses, checklists, feedback, booking clicks, users, and refresh tokens persist in the configured SQLAlchemy database.
3. **Resilient External Providers:** Gemini, OpenAI, and Open-Meteo calls use explicit timeouts, retries (where applicable), strict Pydantic validation, and deterministic fallbacks.
4. **Offline-First Android:** Room v2 stores saved trips (with `clientTripId`, `syncStatus`, `syncVersion`), cached destinations, cached attractions, pending sync queue, local expenses, and local checklists. `TripSyncWorker` flushes queued changes to `POST /v1/trips/sync` with idempotency and optimistic version conflict detection.
5. **Security:** bcrypt password hashing, JWT access tokens, SHA-256-hashed rotating refresh tokens with reuse detection, strict per-user trip ownership (`403` isolation), explicit CORS allow-list, rate limiting, security headers, non-root Dockerfile, and Android `network_security_config.xml` (HTTPS-only outside localhost/emulator).
