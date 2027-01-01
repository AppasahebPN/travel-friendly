# TripWise AI — Setup Guide

## Prerequisites
- **Python 3.12+** (tested on 3.13.5)
- **JDK 17+** & **Android SDK (compileSdk 35)**
- **Docker Compose** (optional, for local PostGIS + Redis)

## 1. Backend Setup
```bash
cd backend
python -m pip install -r requirements.txt
cp ../.env.example .env
```

### Option A: Zero-setup local SQLite (default)
`DATABASE_URL` defaults to `sqlite+aiosqlite:///./tripwise.db`, automatically creating tables and seeding 52 curated Indian destinations on first startup.
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Option B: PostgreSQL + PostGIS + Redis
```bash
cd infrastructure
docker-compose up -d
cd ../backend
# Set DATABASE_URL=postgresql+asyncpg://tripwise:tripwise_dev@localhost:5432/tripwise_db in .env
alembic upgrade head
python ../scripts/seed_db.py
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 2. AI & Auth Configuration
Set in `.env`:
- `LLM_PROVIDER=demo` (default offline deterministic), `gemini`, or `openai`
- `GEMINI_API_KEY` / `OPENAI_API_KEY` (never commit keys)
- `GOOGLE_OAUTH_CLIENT_ID` (optional for `/v1/auth/google`)
- `APP_SECRET_KEY` and `JWT_SECRET_KEY` (minimum 32 random characters in production)

## 3. Running Backend Tests
```bash
cd backend
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -p pytest_asyncio.plugin tests -v
```
PowerShell:
```powershell
cd backend
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
python -m pytest -p pytest_asyncio.plugin tests -v
```

## 4. Android Setup
Open `android/` in Android Studio or build from CLI:
```bash
cd android
./gradlew testDebugUnitTest assembleDebug
```
Debug builds point to `http://10.0.2.2:8000/v1/` (allowed in `network_security_config.xml`). Release builds enforce HTTPS-only and use `TRIPWISE_API_BASE_URL` and keystore env vars.
