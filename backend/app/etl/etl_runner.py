import asyncio
import logging
import time
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import settings
from ..db.database import AsyncSessionLocal, Base, engine
from ..models.models import FactCreditRating, RatingMaster
from .scd2_logic import SCDType2Engine

logger = logging.getLogger(__name__)

# Unified 22-tier Long-Term + Short-Term rating scale across major agencies
RATING_MASTER_SEED: List[tuple[str, int, str]] = [
    # S&P Long Term
    ("AAA", 1, "S&P"), ("AA+", 2, "S&P"), ("AA", 3, "S&P"), ("AA-", 4, "S&P"),
    ("A+", 5, "S&P"), ("A", 6, "S&P"), ("A-", 7, "S&P"),
    ("BBB+", 8, "S&P"), ("BBB", 9, "S&P"), ("BBB-", 10, "S&P"),
    ("BB+", 11, "S&P"), ("BB", 12, "S&P"), ("BB-", 13, "S&P"),
    ("B+", 14, "S&P"), ("B", 15, "S&P"), ("B-", 16, "S&P"),
    ("CCC+", 17, "S&P"), ("CCC", 18, "S&P"), ("CCC-", 19, "S&P"),
    ("CC", 20, "S&P"), ("C", 21, "S&P"), ("D", 22, "S&P"),
    # S&P Short Term
    ("A-1+", 1, "S&P"), ("A-1", 3, "S&P"), ("A-2", 6, "S&P"), ("A-3", 9, "S&P"),

    # Fitch Long Term
    ("AAA", 1, "Fitch"), ("AA+", 2, "Fitch"), ("AA", 3, "Fitch"), ("AA-", 4, "Fitch"),
    ("A+", 5, "Fitch"), ("A", 6, "Fitch"), ("A-", 7, "Fitch"),
    ("BBB+", 8, "Fitch"), ("BBB", 9, "Fitch"), ("BBB-", 10, "Fitch"),
    ("BB+", 11, "Fitch"), ("BB", 12, "Fitch"), ("BB-", 13, "Fitch"),
    ("B+", 14, "Fitch"), ("B", 15, "Fitch"), ("B-", 16, "Fitch"),
    ("CCC+", 17, "Fitch"), ("CCC", 18, "Fitch"), ("CCC-", 19, "Fitch"),
    ("CC", 20, "Fitch"), ("C", 21, "Fitch"), ("RD", 22, "Fitch"), ("D", 22, "Fitch"),
    # Fitch Short Term
    ("F1+", 1, "Fitch"), ("F1", 3, "Fitch"), ("F2", 6, "Fitch"), ("F3", 9, "Fitch"),

    # Moody's Long Term
    ("Aaa", 1, "Moody's"), ("Aa1", 2, "Moody's"), ("Aa2", 3, "Moody's"), ("Aa3", 4, "Moody's"),
    ("A1", 5, "Moody's"), ("A2", 6, "Moody's"), ("A3", 7, "Moody's"),
    ("Baa1", 8, "Moody's"), ("Baa2", 9, "Moody's"), ("Baa3", 10, "Moody's"),
    ("Ba1", 11, "Moody's"), ("Ba2", 12, "Moody's"), ("Ba3", 13, "Moody's"),
    ("B1", 14, "Moody's"), ("B2", 15, "Moody's"), ("B3", 16, "Moody's"),
    ("Caa1", 17, "Moody's"), ("Caa2", 18, "Moody's"), ("Caa3", 19, "Moody's"),
    ("Ca", 20, "Moody's"), ("C", 21, "Moody's"),
    # Moody's Short Term
    ("P-1", 2, "Moody's"), ("P-2", 6, "Moody's"), ("P-3", 9, "Moody's"), ("NP", 14, "Moody's"),
]


async def init_tables() -> None:
    """Create database tables if missing and seed RatingMaster."""
    db_path = settings.DATABASE_URL.replace("sqlite+aiosqlite:///", "")
    if db_path and not db_path.startswith(":memory:"):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        await seed_rating_master(session)
    logger.info("Database tables and RatingMaster initialized.")


async def seed_rating_master(session: AsyncSession) -> None:
    """Populate normalized agency-to-rank mappings idempotently."""
    existing_rows = await session.execute(
        select(RatingMaster.vendor_code, RatingMaster.rating_code)
    )
    existing_pairs = {(row.vendor_code, row.rating_code) for row in existing_rows.all()}

    added = 0
    for code, rank, vendor in RATING_MASTER_SEED:
        if (vendor, code) not in existing_pairs:
            session.add(RatingMaster(rating_code=code, rating_rank=rank, vendor_code=vendor))
            added += 1

    if added:
        await session.commit()
        logger.info("Seeded %d RatingMaster entries.", added)


async def run_full_etl(
    raw_data_dir: Path | str | None = None,
    session: Optional[AsyncSession] = None,
) -> Dict[str, object]:
    """Load all CSV files from raw_data_dir, sort globally, and execute SCD Type-2 ETL."""
    start = time.perf_counter()
    data_dir = Path(raw_data_dir) if raw_data_dir else settings.RAW_DATA_DIR

    if not data_dir.exists():
        raise FileNotFoundError(f"Raw data directory not found: {data_dir}")

    csv_files = sorted(data_dir.glob("*.csv"))
    if not csv_files:
        return {
            "files_processed": 0,
            "records_processed": 0,
            "records_inserted": 0,
            "records_updated": 0,
            "records_skipped": 0,
            "duration_ms": round((time.perf_counter() - start) * 1000, 2),
        }

    frames = []
    for file_path in csv_files:
        logger.info("Reading CSV feed: %s", file_path.name)
        df = pd.read_csv(file_path)
        if not df.empty:
            frames.append(df)

    combined_df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

    if session is not None:
        etl_engine = SCDType2Engine(session)
        counts = await etl_engine.run_etl_batch(combined_df)
    else:
        async with AsyncSessionLocal() as own_session:
            etl_engine = SCDType2Engine(own_session)
            counts = await etl_engine.run_etl_batch(combined_df)

    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    logger.info("ETL completed in %.2f ms: %s", duration_ms, counts)
    return {
        "files_processed": len(csv_files),
        "records_processed": counts["processed"],
        "records_inserted": counts["inserted"],
        "records_updated": counts["updated"],
        "records_skipped": counts["skipped"],
        "duration_ms": duration_ms,
    }


async def ensure_initialized_and_seeded() -> None:
    """Ensure schema exists and seed raw CSV feeds if the fact table is empty."""
    await init_tables()
    if not settings.AUTO_SEED_ON_STARTUP:
        return

    async with AsyncSessionLocal() as session:
        fact_count = (await session.execute(select(func.count(FactCreditRating.rating_id)))).scalar() or 0
        if fact_count == 0 and settings.RAW_DATA_DIR.exists():
            logger.info("Fact table is empty; auto-seeding from %s", settings.RAW_DATA_DIR)
            await run_full_etl(settings.RAW_DATA_DIR, session=session)


async def _cli_main() -> None:
    await init_tables()
    await run_full_etl(settings.RAW_DATA_DIR)


if __name__ == "__main__":
    asyncio.run(_cli_main())
