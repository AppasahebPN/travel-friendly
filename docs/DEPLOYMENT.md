# TripWise AI — Deployment & Security Guide

## 1. Backend Production Deployment
The hardened `backend/Dockerfile` runs as a non-root user (`app`) with a `/v1/health` container healthcheck and 2 Uvicorn workers.

```bash
docker build -t tripwise-backend:1.0.0 ./backend
docker run -p 8000:8000 --env-file .env tripwise-backend:1.0.0
```

### Required Production Environment Variables
```ini
APP_ENV=production
APP_DEBUG=false
APP_SECRET_KEY=<random-32+-chars>
JWT_SECRET_KEY=<random-32+-chars>
CORS_ORIGINS=https://app.yourdomain.com
DATABASE_URL=postgresql+asyncpg://<user>:<pass>@<host>:5432/tripwise_db
AUTO_CREATE_TABLES=false
AUTO_SEED_IF_EMPTY=false
LLM_PROVIDER=gemini
GEMINI_API_KEY=<secret>
OPENAI_API_KEY=<optional-secret>
GOOGLE_OAUTH_CLIENT_ID=<optional-client-id>
RATE_LIMIT_REQUESTS_PER_MINUTE=120
```

Startup automatically refuses to boot in `APP_ENV=production` if placeholder/short secrets, `APP_DEBUG=true`, or wildcard `CORS_ORIGINS=*` are set.

Run migrations before starting production workers:
```bash
cd backend
alembic upgrade head
python ../scripts/seed_db.py
```

## 2. Android Release Build
`android/app/build.gradle.kts` enables R8 minification (`isMinifyEnabled = true`), resource shrinking (`isShrinkResources = true`), HTTPS-only `network_security_config.xml`, and externalized signing configuration:

```bash
export TRIPWISE_API_BASE_URL="https://api.yourdomain.com/v1/"
export TRIPWISE_KEYSTORE_PATH="/path/to/tripwise-release.jks"
export TRIPWISE_KEYSTORE_PASSWORD="<secret>"
export TRIPWISE_KEYSTORE_ALIAS="tripwise"
export TRIPWISE_KEY_PASSWORD="<secret>"
cd android
./gradlew bundleRelease
```

Never commit keystores, `.env` files, or API keys.

## 3. CI/CD
GitHub Actions (`.github/workflows/ci.yml`) runs:
- Backend syntax/import check (`python -m compileall`) and full `pytest` suite
- Android `testDebugUnitTest`, `assembleDebug`, and `lintDebug`

## Release prerequisites

Production requires a PostgreSQL DATABASE_URL using postgresql+asyncpg and a private Redis 7+
REDIS_URL for shared throttling. Configure trusted proxy forwarding so the API sees the
client IP. Exclude raw share URLs, query strings, guest keys and bearer credentials from logs.
Back up before applying Alembic through 003_trip_ownership. Future account deletion also
deletes owned trips. The migration expects the default PostgreSQL constraint from revision 001.

Deploy the updated API and Android client together. Existing installations must sign in
again. The old mixed-owner Room file is retained separately and is never automatically
imported. Plan verified recovery for any legacy local data before rolling out.
