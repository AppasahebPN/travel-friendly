"""TripWise AI — Shared pytest fixtures using a real async SQLite database."""

from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import create_app
from app.models import models as _models  # noqa: F401
from app.services.seeder import seed_database_session


@pytest.fixture
async def db_session_factory():
    """Fresh in-memory SQLite DB seeded with all 52 curated Indian destinations."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as seed_session:
        await seed_database_session(seed_session)
        await seed_session.commit()

    yield factory
    await engine.dispose()


@pytest.fixture
async def client(db_session_factory):
    """Async HTTP test client wired to the isolated test DB."""
    app = create_app()

    async def _override_get_db():
        async with db_session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = _override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
