from datetime import UTC, datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.config import settings
from ...etl import etl_runner
from ...schemas.schemas import (
    AnalyticsOverview,
    DashStats,
    LogItem,
    RatingHistoryItem,
    SecurityWithRatings,
    SyncResponse,
)
from ...services import rating_service
from ..deps import get_db

router = APIRouter(tags=["ratings"])


@router.get("/stats", response_model=DashStats)
async def get_stats(db: AsyncSession = Depends(get_db)):
    return await rating_service.get_dashboard_stats(db)


@router.get("/analytics", response_model=AnalyticsOverview)
async def get_analytics(db: AsyncSession = Depends(get_db)):
    return await rating_service.get_analytics_overview(db)


@router.get("/securities", response_model=List[SecurityWithRatings])
async def list_securities(
    search: Optional[str] = Query(default=None, description="Filter by security ID or exchange"),
    db: AsyncSession = Depends(get_db),
):
    return await rating_service.list_securities(db, search=search)


@router.get("/securities/{security_id}/history", response_model=List[RatingHistoryItem])
async def get_history(security_id: str, db: AsyncSession = Depends(get_db)):
    history = await rating_service.get_security_history(db, security_id)
    if not history:
        raise HTTPException(status_code=404, detail=f"Security '{security_id}' not found")
    return history


@router.post("/etl/sync", response_model=SyncResponse)
async def trigger_sync(db: AsyncSession = Depends(get_db)):
    try:
        result = await etl_runner.run_full_etl(settings.RAW_DATA_DIR, session=db)
        return {
            "status": "success",
            "message": "ETL synchronization complete",
            **result,
        }
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/export")
async def export_data(db: AsyncSession = Depends(get_db)):
    workbook_stream = await rating_service.build_export_workbook(db)
    filename = f"Credit_Rating_Report_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}.xlsx"
    return StreamingResponse(
        workbook_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/logs", response_model=List[LogItem])
async def get_system_logs(
    limit: int = Query(default=30, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    return await rating_service.get_system_logs(db, limit=limit)
