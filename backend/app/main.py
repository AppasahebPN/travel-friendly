"""TripWise AI — FastAPI Application Entry Point (Production-Hardened)."""

from __future__ import annotations

import logging
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.auth_routes import auth_router
from app.api.routes import router as v1_router
from app.core.config import Environment, get_settings
from app.core.database import async_session_factory, init_database_tables
from app.services.seeder import seed_if_empty

logger = logging.getLogger("tripwise")


def _configure_logging(level_name: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level_name.upper(), logging.INFO),
        format="%(asctime)s level=%(levelname)s logger=%(name)s msg=%(message)s",
    )


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    _configure_logging(settings.log_level)

    prod_errors = settings.validate_production_settings()
    if prod_errors:
        raise RuntimeError(f"Invalid production configuration: {'; '.join(prod_errors)}")

    if settings.auto_create_tables:
        try:
            await init_database_tables()
            if settings.auto_seed_if_empty:
                async with async_session_factory() as session:
                    await seed_if_empty(session)
        except Exception as exc:
            logger.warning("Startup DB initialization skipped or failed: %s", exc)
    if settings.app_env != Environment.PRODUCTION:
        yield
        return

    from redis.asyncio import Redis
    async with Redis.from_url(settings.redis_url, socket_timeout=2, socket_connect_timeout=2) as redis:
        await redis.ping()
        _app.state.rate_store = redis
        yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        description=(
            "Production-grade travel planning API for budget travelers in India. "
            "Combines deterministic integer-paise budgeting, rule-based recommendations, "
            "Haversine itinerary optimization, Open-Meteo weather, and configurable AI providers."
        ),
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # CORS — explicit allow-list from environment (never '*' with allow_credentials=True)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID", "X-Guest-Key"],
    )

    # Simple sliding-window rate limiter & security headers middleware
    request_buckets: dict[str, deque[float]] = defaultdict(deque)
    max_rpm = max(10, settings.rate_limit_requests_per_minute)

    @app.middleware("http")
    async def security_and_rate_limit(request: Request, call_next):
        start = time.monotonic()
        client_ip = request.client.host if request.client else "unknown"
        path = request.url.path

        if path not in ("/", "/v1/health", "/docs", "/openapi.json"):
            auth = path.rstrip("/") in {"/v1/auth/login", "/v1/auth/register", "/v1/auth/google"}
            key = f"tripwise:rate:{'auth' if auth else 'api'}:{client_ip}"
            limit = min(10, max_rpm) if auth else max_rpm
            if settings.app_env == Environment.PRODUCTION:
                try:
                    async with request.app.state.rate_store.pipeline(transaction=True) as pipe:
                        pipe.incr(key)
                        pipe.expire(key, 60, nx=True)
                        count, _ = await pipe.execute()
                except Exception:
                    logger.error("Rate limit store unavailable")
                    return JSONResponse(status_code=503, content={"detail": "Service unavailable"})
            else:
                now = time.monotonic()
                bucket = request_buckets[key]
                while bucket and now - bucket[0] > 60:
                    bucket.popleft()
                if len(bucket) < limit:
                    bucket.append(now)
                    count = len(bucket)
                else:
                    count = limit + 1
            if count > limit:
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={"detail": "Rate limit exceeded. Please try again shortly."},
                )

        response = await call_next(request)
        duration_ms = round((time.monotonic() - start) * 1000, 1)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-Response-Time-Ms"] = str(duration_ms)
        path = getattr(request.scope.get("route"), "path", "<unmatched>")
        logger.info("method=%s path=%s status=%s duration_ms=%s", request.method, path, response.status_code, duration_ms)
        return response

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_request: Request, exc: Exception):
        logger.exception("Unhandled server exception: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "An internal server error occurred."},
        )

    app.include_router(auth_router)
    app.include_router(v1_router)

    @app.get("/", tags=["root"])
    async def root():
        return {
            "app": settings.app_name,
            "tagline": "Explore More. Spend Less.",
            "version": settings.app_version,
            "docs": "/docs",
            "demo_mode": settings.demo_mode,
        }

    return app


app = create_app()
