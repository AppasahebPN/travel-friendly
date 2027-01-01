"""TripWise AI — Database Seeding CLI Script.

Populates PostgreSQL (or configured SQLite DB) with 52 curated Indian destinations,
attractions, entry fees, accommodations, seasonal conditions, and transport options.
Idempotent: Safe to run multiple times without duplicating data.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Allow running directly from repository root or scripts/
BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.database import async_session_factory, init_database_tables
from app.services.seeder import seed_database_session


async def seed_database() -> None:
    print("Connecting to database and seeding curated destinations...")
    await init_database_tables()
    async with async_session_factory() as session:
        inserted = await seed_database_session(session)
        await session.commit()
    print(f"Database seeding completed! Newly inserted destinations: {inserted}")


if __name__ == "__main__":
    asyncio.run(seed_database())
