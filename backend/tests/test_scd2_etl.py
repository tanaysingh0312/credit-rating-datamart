import pandas as pd
import pytest
from sqlalchemy import select

from app.etl.scd2_logic import SCDType2Engine
from app.models.models import DimVendor, FactCreditRating


@pytest.mark.asyncio
async def test_scd2_lifecycle_and_idempotency(db_session):
    engine = SCDType2Engine(db_session)

    df = pd.DataFrame([
        {
            "SecurityId": "TEST001",
            "VendorCode": "S&P",
            "RatingType": "Long Term",
            "ExchangeCode": "NYSE",
            "RatingDate": "2024-01-10",
            "RatingCode": "AA",
        },
        {
            "SecurityId": "TEST001",
            "VendorCode": "S&P",
            "RatingType": "Long Term",
            "ExchangeCode": "NYSE",
            "RatingDate": "2024-03-15",
            "RatingCode": "AA",  # Unchanged -> skipped
        },
        {
            "SecurityId": "TEST001",
            "VendorCode": "S&P",
            "RatingType": "Long Term",
            "ExchangeCode": "NYSE",
            "RatingDate": "2024-06-01",
            "RatingCode": "A+",  # Downgrade -> expires AA, inserts A+
        },
    ])

    first_run = await engine.run_etl_batch(df)
    assert first_run == {"processed": 3, "inserted": 1, "updated": 1, "skipped": 1}

    # Re-running the exact same batch must be completely idempotent
    second_run = await engine.run_etl_batch(df)
    assert second_run == {"processed": 3, "inserted": 0, "updated": 0, "skipped": 3}

    facts = (
        await db_session.execute(
            select(FactCreditRating).order_by(FactCreditRating.rating_start_date.asc())
        )
    ).scalars().all()
    assert len(facts) == 2

    old_fact, active_fact = facts
    assert old_fact.rating_code == "AA"
    assert old_fact.rating_end_date == pd.Timestamp("2024-06-01").to_pydatetime()
    assert old_fact.previous_rating_code is None

    assert active_fact.rating_code == "A+"
    assert active_fact.rating_end_date is None
    assert active_fact.previous_rating_code == "AA"


@pytest.mark.asyncio
async def test_unknown_vendors_receive_unique_ids(db_session):
    engine = SCDType2Engine(db_session)
    df = pd.DataFrame([
        {
            "SecurityId": "TEST002",
            "VendorCode": "JCR",
            "RatingType": "Long Term",
            "ExchangeCode": "TSE",
            "RatingDate": "2024-02-01",
            "RatingCode": "AA",
        },
        {
            "SecurityId": "TEST002",
            "VendorCode": "DBR",
            "RatingType": "Long Term",
            "ExchangeCode": "TSE",
            "RatingDate": "2024-02-01",
            "RatingCode": "AA",
        },
    ])
    result = await engine.run_etl_batch(df)
    assert result["inserted"] == 2

    vendors = (await db_session.execute(select(DimVendor))).scalars().all()
    vendor_ids = [v.vendor_id for v in vendors]
    assert len(vendor_ids) == len(set(vendor_ids))
