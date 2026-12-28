import logging
from datetime import datetime
from typing import Dict

import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.models import DimRatingType, DimSecurity, DimVendor, FactCreditRating, utc_now

logger = logging.getLogger(__name__)

KNOWN_VENDORS: Dict[str, tuple[int, str, str]] = {
    "S&P": (1, "S&P Global Ratings", "USA"),
    "Moody's": (2, "Moody's Investors Service", "USA"),
    "Fitch": (3, "Fitch Ratings", "USA"),
}

REQUIRED_COLUMNS = {
    "SecurityId",
    "VendorCode",
    "RatingType",
    "ExchangeCode",
    "RatingDate",
    "RatingCode",
}


class SCDType2Engine:
    """Slowly Changing Dimension Type-2 engine for credit rating ingestion."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create_vendor(self, vendor_code: str) -> int:
        stmt = select(DimVendor).where(DimVendor.vendor_code == vendor_code)
        result = await self.session.execute(stmt)
        vendor = result.scalar_one_or_none()

        if not vendor:
            if vendor_code in KNOWN_VENDORS:
                vendor_id, full_name, country = KNOWN_VENDORS[vendor_code]
            else:
                max_id_stmt = select(func.coalesce(func.max(DimVendor.vendor_id), 100))
                max_id = (await self.session.execute(max_id_stmt)).scalar() or 100
                vendor_id = max_id + 1
                full_name = f"{vendor_code} Rating Agency"
                country = "Global"

            vendor = DimVendor(
                vendor_id=vendor_id,
                vendor_code=vendor_code,
                vendor_full_name=full_name,
                country=country,
            )
            self.session.add(vendor)
            await self.session.flush()
        return vendor.vendor_key

    async def get_or_create_rating_type(self, type_code: str) -> int:
        stmt = select(DimRatingType).where(DimRatingType.rating_type_code == type_code)
        result = await self.session.execute(stmt)
        rt = result.scalar_one_or_none()

        if not rt:
            rt = DimRatingType(
                rating_type_code=type_code,
                rating_type_name=type_code.replace("_", " ").title(),
            )
            self.session.add(rt)
            await self.session.flush()
        return rt.rating_type_key

    async def get_or_create_security(self, security_id: str, exchange: str) -> int:
        stmt = select(DimSecurity).where(
            (DimSecurity.security_id == security_id) & (DimSecurity.is_current == True)  # noqa: E712
        )
        result = await self.session.execute(stmt)
        sec = result.scalar_one_or_none()

        if not sec:
            sec = DimSecurity(
                security_id=security_id,
                exchange_code=exchange,
                valid_from=utc_now(),
                is_current=True,
            )
            self.session.add(sec)
            await self.session.flush()
        return sec.security_key

    async def process_rating(self, row: pd.Series) -> str:
        """Process a single chronological rating record; returns 'inserted', 'updated', or 'skipped'."""
        vendor_code = str(row["VendorCode"]).strip()
        security_id = str(row["SecurityId"]).strip()
        exchange_code = str(row["ExchangeCode"]).strip()
        rating_type = str(row["RatingType"]).strip()
        new_rating_code = str(row["RatingCode"]).strip()
        new_start_date: datetime = pd.to_datetime(row["RatingDate"]).to_pydatetime()

        vendor_key = await self.get_or_create_vendor(vendor_code)
        security_key = await self.get_or_create_security(security_id, exchange_code)
        rating_type_key = await self.get_or_create_rating_type(rating_type)

        # Idempotency check: skip if this exact historical event was already loaded
        dup_stmt = select(FactCreditRating.rating_id).where(
            (FactCreditRating.security_key == security_key)
            & (FactCreditRating.vendor_key == vendor_key)
            & (FactCreditRating.rating_type_key == rating_type_key)
            & (FactCreditRating.rating_start_date == new_start_date)
            & (FactCreditRating.rating_code == new_rating_code)
        )
        if (await self.session.execute(dup_stmt)).scalar_one_or_none() is not None:
            return "skipped"

        # Look up the current active rating for (security, vendor, rating_type)
        active_stmt = select(FactCreditRating).where(
            (FactCreditRating.security_key == security_key)
            & (FactCreditRating.vendor_key == vendor_key)
            & (FactCreditRating.rating_type_key == rating_type_key)
            & (FactCreditRating.rating_end_date.is_(None))
        )
        existing = (await self.session.execute(active_stmt)).scalar_one_or_none()

        if not existing:
            new_fact = FactCreditRating(
                security_key=security_key,
                vendor_key=vendor_key,
                rating_type_key=rating_type_key,
                rating_code=new_rating_code,
                rating_start_date=new_start_date,
                previous_rating_code=None,
            )
            self.session.add(new_fact)
            logger.info("Inserted NEW rating for %s (%s): %s", security_id, vendor_code, new_rating_code)
            return "inserted"

        if new_start_date < existing.rating_start_date:
            logger.debug(
                "Skipping out-of-order historical row for %s (%s) on %s (< active %s)",
                security_id,
                vendor_code,
                new_start_date,
                existing.rating_start_date,
            )
            return "skipped"

        if existing.rating_code != new_rating_code:
            existing.rating_end_date = new_start_date
            new_fact = FactCreditRating(
                security_key=security_key,
                vendor_key=vendor_key,
                rating_type_key=rating_type_key,
                rating_code=new_rating_code,
                rating_start_date=new_start_date,
                previous_rating_code=existing.rating_code,
            )
            self.session.add(new_fact)
            logger.info(
                "UPDATED rating for %s (%s): %s -> %s",
                security_id,
                vendor_code,
                existing.rating_code,
                new_rating_code,
            )
            return "updated"

        return "skipped"

    async def run_etl_batch(self, df: pd.DataFrame) -> Dict[str, int]:
        """Validate, sort chronologically, and ingest a DataFrame of rating records."""
        if df.empty:
            return {"processed": 0, "inserted": 0, "updated": 0, "skipped": 0}

        missing = REQUIRED_COLUMNS - set(df.columns)
        if missing:
            raise ValueError(f"Missing required ETL columns: {sorted(missing)}")

        clean_df = df.dropna(subset=list(REQUIRED_COLUMNS)).copy()
        clean_df["RatingDate"] = pd.to_datetime(clean_df["RatingDate"])
        clean_df = clean_df.drop_duplicates(
            subset=["SecurityId", "VendorCode", "RatingType", "RatingDate", "RatingCode"]
        )
        clean_df = clean_df.sort_values(
            by=["SecurityId", "VendorCode", "RatingType", "RatingDate"]
        )

        counts = {"processed": 0, "inserted": 0, "updated": 0, "skipped": 0}
        for _, row in clean_df.iterrows():
            outcome = await self.process_rating(row)
            counts["processed"] += 1
            counts[outcome] += 1

        await self.session.commit()
        return counts
