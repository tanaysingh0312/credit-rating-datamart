import io
from collections import defaultdict
from typing import Any, Dict, List, Optional

import pandas as pd
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.models import (
    DimRatingType,
    DimSecurity,
    DimVendor,
    FactCreditRating,
    RatingMaster,
)


async def get_dashboard_stats(db: AsyncSession) -> Dict[str, Any]:
    """Compute portfolio-wide KPIs, divergence score, and vendor agreement percentage."""
    total_sec = (
        await db.execute(
            select(func.count(DimSecurity.security_key)).where(DimSecurity.is_current.is_(True))
        )
    ).scalar() or 0

    active_ratings = (
        await db.execute(
            select(func.count(FactCreditRating.rating_id)).where(
                FactCreditRating.rating_end_date.is_(None)
            )
        )
    ).scalar() or 0

    total_historical = (
        await db.execute(select(func.count(FactCreditRating.rating_id)))
    ).scalar() or 0

    rank_stmt = (
        select(
            FactCreditRating.security_key,
            func.max(RatingMaster.rating_rank).label("max_rank"),
            func.min(RatingMaster.rating_rank).label("min_rank"),
        )
        .join(DimVendor, FactCreditRating.vendor_key == DimVendor.vendor_key)
        .join(
            RatingMaster,
            and_(
                FactCreditRating.rating_code == RatingMaster.rating_code,
                DimVendor.vendor_code == RatingMaster.vendor_code,
            ),
        )
        .where(FactCreditRating.rating_end_date.is_(None))
        .group_by(FactCreditRating.security_key)
    )
    rank_results = (await db.execute(rank_stmt)).all()
    ranges = [r.max_rank - r.min_rank for r in rank_results]
    avg_div = sum(ranges) / len(ranges) if ranges else 0.0
    anomalous_count = sum(1 for diff in ranges if diff >= 5)
    agreement_pct = 100.0 if avg_div == 0 else round(max(0.0, 100.0 - (avg_div * 10.0)), 1)

    return {
        "total_securities": total_sec,
        "active_ratings": active_ratings,
        "avg_divergence_score": round(avg_div, 2),
        "vendor_agreement_pct": agreement_pct,
        "total_historical_records": total_historical,
        "anomalous_securities_count": anomalous_count,
    }


async def get_security_history(db: AsyncSession, security_id: str) -> List[Dict[str, Any]]:
    """Return full SCD Type-2 history for a given security, enriched with normalized ranks."""
    stmt = (
        select(
            FactCreditRating.rating_code,
            FactCreditRating.rating_start_date,
            FactCreditRating.rating_end_date,
            FactCreditRating.previous_rating_code,
            DimVendor.vendor_code,
            DimRatingType.rating_type_code.label("rating_type"),
            RatingMaster.rating_rank,
        )
        .join(DimSecurity, FactCreditRating.security_key == DimSecurity.security_key)
        .join(DimVendor, FactCreditRating.vendor_key == DimVendor.vendor_key)
        .join(DimRatingType, FactCreditRating.rating_type_key == DimRatingType.rating_type_key)
        .outerjoin(
            RatingMaster,
            and_(
                FactCreditRating.rating_code == RatingMaster.rating_code,
                DimVendor.vendor_code == RatingMaster.vendor_code,
            ),
        )
        .where(DimSecurity.security_id == security_id)
        .order_by(FactCreditRating.rating_start_date.desc(), FactCreditRating.rating_id.desc())
    )
    rows = (await db.execute(stmt)).all()
    return [
        {
            "rating_code": r.rating_code,
            "rating_start_date": r.rating_start_date,
            "rating_end_date": r.rating_end_date,
            "previous_rating_code": r.previous_rating_code,
            "vendor_code": r.vendor_code,
            "rating_type": r.rating_type,
            "rating_rank": r.rating_rank,
        }
        for r in rows
    ]


async def list_securities(
    db: AsyncSession, search: Optional[str] = None
) -> List[Dict[str, Any]]:
    """List current securities with active vendor ratings and divergence score in two batched queries."""
    sec_stmt = select(DimSecurity).where(DimSecurity.is_current.is_(True))
    if search:
        pattern = f"%{search.strip()}%"
        sec_stmt = sec_stmt.where(
            DimSecurity.security_id.ilike(pattern) | DimSecurity.exchange_code.ilike(pattern)
        )
    sec_stmt = sec_stmt.order_by(DimSecurity.security_id.asc())
    securities = (await db.execute(sec_stmt)).scalars().all()

    if not securities:
        return []

    sec_keys = [s.security_key for s in securities]
    ratings_stmt = (
        select(
            FactCreditRating.security_key,
            FactCreditRating.rating_code,
            FactCreditRating.rating_start_date,
            FactCreditRating.rating_end_date,
            FactCreditRating.previous_rating_code,
            DimVendor.vendor_code,
            DimRatingType.rating_type_code.label("rating_type"),
            RatingMaster.rating_rank,
        )
        .join(DimVendor, FactCreditRating.vendor_key == DimVendor.vendor_key)
        .join(DimRatingType, FactCreditRating.rating_type_key == DimRatingType.rating_type_key)
        .outerjoin(
            RatingMaster,
            and_(
                FactCreditRating.rating_code == RatingMaster.rating_code,
                DimVendor.vendor_code == RatingMaster.vendor_code,
            ),
        )
        .where(
            FactCreditRating.security_key.in_(sec_keys)
            & FactCreditRating.rating_end_date.is_(None)
        )
        .order_by(DimVendor.vendor_code.asc())
    )
    rating_rows = (await db.execute(ratings_stmt)).all()

    ratings_by_sec: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    ranks_by_sec: Dict[int, List[int]] = defaultdict(list)
    for r in rating_rows:
        ratings_by_sec[r.security_key].append(
            {
                "vendor_code": r.vendor_code,
                "rating_type": r.rating_type,
                "rating_code": r.rating_code,
                "rating_start_date": r.rating_start_date,
                "rating_end_date": r.rating_end_date,
                "previous_rating_code": r.previous_rating_code,
                "rating_rank": r.rating_rank,
            }
        )
        if r.rating_rank is not None:
            ranks_by_sec[r.security_key].append(r.rating_rank)

    response = []
    for sec in securities:
        ranks = ranks_by_sec.get(sec.security_key, [])
        divergence = (max(ranks) - min(ranks)) if len(ranks) >= 2 else 0
        response.append(
            {
                "security_id": sec.security_id,
                "exchange_code": sec.exchange_code,
                "divergence_score": divergence,
                "current_ratings": ratings_by_sec.get(sec.security_key, []),
            }
        )
    return response


async def get_system_logs(db: AsyncSession, limit: int = 30) -> List[Dict[str, Any]]:
    """Return latest rating ingestion and SCD Type-2 transition events."""
    stmt = (
        select(
            FactCreditRating.loaded_at,
            FactCreditRating.rating_code,
            FactCreditRating.previous_rating_code,
            DimSecurity.security_id,
            DimVendor.vendor_code,
        )
        .join(DimSecurity, FactCreditRating.security_key == DimSecurity.security_key)
        .join(DimVendor, FactCreditRating.vendor_key == DimVendor.vendor_key)
        .order_by(FactCreditRating.loaded_at.desc(), FactCreditRating.rating_id.desc())
        .limit(limit)
    )
    rows = (await db.execute(stmt)).all()
    logs = []
    for r in rows:
        if r.previous_rating_code:
            event = "RATING_CHANGE"
            msg = (
                f"Security {r.security_id} transitioned {r.previous_rating_code} -> "
                f"{r.rating_code} ({r.vendor_code})"
            )
        else:
            event = "INITIAL_LOAD"
            msg = f"Initial rating ingested for {r.security_id}: {r.rating_code} ({r.vendor_code})"

        logs.append(
            {
                "timestamp": r.loaded_at,
                "event": event,
                "security_id": r.security_id,
                "vendor_code": r.vendor_code,
                "message": msg,
                "status": "SUCCESS",
            }
        )
    return logs


async def get_analytics_overview(db: AsyncSession) -> Dict[str, Any]:
    """Compute real vendor coverage, quality tiers, and top divergent securities."""
    vendors = (await db.execute(select(DimVendor).order_by(DimVendor.vendor_code))).scalars().all()
    vendor_coverage = []
    for v in vendors:
        active_cnt = (
            await db.execute(
                select(func.count(FactCreditRating.rating_id)).where(
                    (FactCreditRating.vendor_key == v.vendor_key)
                    & FactCreditRating.rating_end_date.is_(None)
                )
            )
        ).scalar() or 0
        hist_cnt = (
            await db.execute(
                select(func.count(FactCreditRating.rating_id)).where(
                    FactCreditRating.vendor_key == v.vendor_key
                )
            )
        ).scalar() or 0
        vendor_coverage.append(
            {
                "vendor_code": v.vendor_code,
                "vendor_full_name": v.vendor_full_name,
                "active_count": active_cnt,
                "historical_count": hist_cnt,
            }
        )

    active_ranks_stmt = (
        select(RatingMaster.rating_rank)
        .select_from(FactCreditRating)
        .join(DimVendor, FactCreditRating.vendor_key == DimVendor.vendor_key)
        .join(
            RatingMaster,
            and_(
                FactCreditRating.rating_code == RatingMaster.rating_code,
                DimVendor.vendor_code == RatingMaster.vendor_code,
            ),
        )
        .where(FactCreditRating.rating_end_date.is_(None))
    )
    ranks = [r[0] for r in (await db.execute(active_ranks_stmt)).all()]
    tiers = {"Prime / High (AAA-AA-)": 0, "Upper-Med (A+-BBB-)": 0, "Speculative (BB+-B-)": 0, "Distressed (CCC-D)": 0}
    for rank in ranks:
        if rank <= 4:
            tiers["Prime / High (AAA-AA-)"] += 1
        elif rank <= 10:
            tiers["Upper-Med (A+-BBB-)"] += 1
        elif rank <= 16:
            tiers["Speculative (BB+-B-)"] += 1
        else:
            tiers["Distressed (CCC-D)"] += 1

    tier_distribution = [{"tier": k, "count": v} for k, v in tiers.items()]

    secs = await list_securities(db)
    sorted_secs = sorted(secs, key=lambda x: x["divergence_score"] or 0, reverse=True)[:5]
    top_divergent = [
        {
            "security_id": s["security_id"],
            "exchange_code": s["exchange_code"],
            "divergence_score": s["divergence_score"] or 0,
            "ratings_summary": ", ".join(
                f"{r['vendor_code']}: {r['rating_code']}" for r in s["current_ratings"]
            ),
        }
        for s in sorted_secs
    ]

    initial_loads = (
        await db.execute(
            select(func.count(FactCreditRating.rating_id)).where(
                FactCreditRating.previous_rating_code.is_(None)
            )
        )
    ).scalar() or 0
    rating_changes = (
        await db.execute(
            select(func.count(FactCreditRating.rating_id)).where(
                FactCreditRating.previous_rating_code.is_not(None)
            )
        )
    ).scalar() or 0

    return {
        "vendor_coverage": vendor_coverage,
        "tier_distribution": tier_distribution,
        "top_divergent_securities": top_divergent,
        "initial_loads": initial_loads,
        "rating_changes": rating_changes,
    }


async def build_export_workbook(db: AsyncSession) -> io.BytesIO:
    """Generate an in-memory Excel workbook with current and historical ratings sheets."""
    active_stmt = (
        select(
            DimSecurity.security_id.label("SecurityId"),
            DimSecurity.exchange_code.label("ExchangeCode"),
            DimVendor.vendor_code.label("VendorCode"),
            DimRatingType.rating_type_code.label("RatingType"),
            FactCreditRating.rating_code.label("CurrentRating"),
            FactCreditRating.previous_rating_code.label("PreviousRating"),
            FactCreditRating.rating_start_date.label("EffectiveDate"),
        )
        .join(DimSecurity, FactCreditRating.security_key == DimSecurity.security_key)
        .join(DimVendor, FactCreditRating.vendor_key == DimVendor.vendor_key)
        .join(DimRatingType, FactCreditRating.rating_type_key == DimRatingType.rating_type_key)
        .where(FactCreditRating.rating_end_date.is_(None))
        .order_by(DimSecurity.security_id, DimVendor.vendor_code)
    )
    active_rows = [dict(r._mapping) for r in (await db.execute(active_stmt)).all()]

    hist_stmt = (
        select(
            DimSecurity.security_id.label("SecurityId"),
            DimSecurity.exchange_code.label("ExchangeCode"),
            DimVendor.vendor_code.label("VendorCode"),
            DimRatingType.rating_type_code.label("RatingType"),
            FactCreditRating.rating_code.label("RatingCode"),
            FactCreditRating.previous_rating_code.label("PreviousRating"),
            FactCreditRating.rating_start_date.label("StartDate"),
            FactCreditRating.rating_end_date.label("EndDate"),
        )
        .join(DimSecurity, FactCreditRating.security_key == DimSecurity.security_key)
        .join(DimVendor, FactCreditRating.vendor_key == DimVendor.vendor_key)
        .join(DimRatingType, FactCreditRating.rating_type_key == DimRatingType.rating_type_key)
        .order_by(DimSecurity.security_id, FactCreditRating.rating_start_date.desc())
    )
    hist_rows = [dict(r._mapping) for r in (await db.execute(hist_stmt)).all()]

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        pd.DataFrame(active_rows).to_excel(writer, index=False, sheet_name="Current Ratings")
        pd.DataFrame(hist_rows).to_excel(writer, index=False, sheet_name="SCD2 History")
    output.seek(0)
    return output
