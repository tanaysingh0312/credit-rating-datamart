from datetime import UTC, datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.database import Base


def utc_now() -> datetime:
    """Return a timezone-naive UTC timestamp for SQLite DateTime compatibility."""
    return datetime.now(UTC).replace(tzinfo=None)


class DimVendor(Base):
    """Rating agency dimension (Moody's, S&P, Fitch)."""

    __tablename__ = "dim_vendor"

    vendor_key: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    vendor_id: Mapped[int] = mapped_column(unique=True, index=True)
    vendor_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    vendor_full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    country: Mapped[Optional[str]] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class DimSecurity(Base):
    """Security dimension supporting SCD Type-2 tracking."""

    __tablename__ = "dim_security"

    security_key: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    security_id: Mapped[str] = mapped_column(String(20), index=True)
    exchange_code: Mapped[str] = mapped_column(String(10))
    valid_from: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    valid_to: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_current: Mapped[bool] = mapped_column(Boolean, default=True)


class DimRatingType(Base):
    """Rating horizon dimension (e.g., Long Term, Short Term)."""

    __tablename__ = "dim_rating_type"

    rating_type_key: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    rating_type_code: Mapped[str] = mapped_column(String(20), unique=True)
    rating_type_name: Mapped[str] = mapped_column(String(100))


class RatingMaster(Base):
    """Normalized rating scale mapping agency codes to a unified ordinal rank."""

    __tablename__ = "rating_master"
    __table_args__ = (
        UniqueConstraint("vendor_code", "rating_code", name="uq_vendor_rating_code"),
    )

    rating_key: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    rating_code: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    rating_rank: Mapped[int] = mapped_column(Integer, nullable=False)
    vendor_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)


class FactCreditRating(Base):
    """SCD Type-2 fact table storing full historical rating lifecycles."""

    __tablename__ = "fact_credit_rating"

    rating_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    security_key: Mapped[int] = mapped_column(ForeignKey("dim_security.security_key"), index=True)
    vendor_key: Mapped[int] = mapped_column(ForeignKey("dim_vendor.vendor_key"), index=True)
    rating_type_key: Mapped[int] = mapped_column(ForeignKey("dim_rating_type.rating_type_key"))

    rating_code: Mapped[str] = mapped_column(String(10), nullable=False)
    rating_start_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    rating_end_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    previous_rating_code: Mapped[Optional[str]] = mapped_column(String(10))

    loaded_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    security: Mapped["DimSecurity"] = relationship()
    vendor: Mapped["DimVendor"] = relationship()
    rating_type: Mapped["DimRatingType"] = relationship()
