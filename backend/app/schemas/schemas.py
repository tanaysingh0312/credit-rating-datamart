from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    status: str
    app: str
    version: str
    database: str


class RatingBase(BaseModel):
    rating_code: str
    rating_start_date: datetime
    rating_end_date: Optional[datetime] = None
    previous_rating_code: Optional[str] = None


class RatingHistoryItem(RatingBase):
    vendor_code: str
    rating_type: str
    rating_rank: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class SecurityWithRatings(BaseModel):
    security_id: str
    exchange_code: str
    divergence_score: Optional[int] = None
    current_ratings: List[RatingHistoryItem]


class DashStats(BaseModel):
    total_securities: int
    active_ratings: int
    avg_divergence_score: float
    vendor_agreement_pct: float
    total_historical_records: int
    anomalous_securities_count: int


class SyncResponse(BaseModel):
    status: str
    message: str
    files_processed: int
    records_processed: int
    records_inserted: int
    records_updated: int
    records_skipped: int
    duration_ms: float


class LogItem(BaseModel):
    timestamp: datetime
    event: str
    security_id: str
    vendor_code: str
    message: str
    status: str


class VendorCoverageItem(BaseModel):
    vendor_code: str
    vendor_full_name: str
    active_count: int
    historical_count: int


class TierDistributionItem(BaseModel):
    tier: str
    count: int


class DivergentSecurityItem(BaseModel):
    security_id: str
    exchange_code: str
    divergence_score: int
    ratings_summary: str


class AnalyticsOverview(BaseModel):
    vendor_coverage: List[VendorCoverageItem]
    tier_distribution: List[TierDistributionItem]
    top_divergent_securities: List[DivergentSecurityItem]
    initial_loads: int
    rating_changes: int
