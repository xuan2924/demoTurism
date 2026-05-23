from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .navigation import Base


class Trip(Base):
    __tablename__ = "Trip"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("User.id", onupdate="CASCADE", ondelete="CASCADE"),
        nullable=False,
    )
    spot_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("Navigation.id", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    source: Mapped[str] = mapped_column(String(16), nullable=False)
    strategy: Mapped[str | None] = mapped_column(String(16), nullable=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    total_distance: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_duration: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (
        Index("idx_trip_user_updated", "user_id", "updated_at"),
        CheckConstraint("`source` IN ('navigation', 'manual')", name="ck_trip_source"),
        CheckConstraint("`status` IN ('planned', 'active', 'completed')", name="ck_trip_status"),
        CheckConstraint("`total_distance` IS NULL OR `total_distance` >= 0", name="ck_trip_total_distance_nonnegative"),
        CheckConstraint("`total_duration` IS NULL OR `total_duration` >= 0", name="ck_trip_total_duration_nonnegative"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"},
    )


class TripSegment(Base):
    __tablename__ = "TripSegment"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    trip_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("Trip.id", onupdate="CASCADE", ondelete="CASCADE"),
        nullable=False,
    )
    spot_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("Navigation.id", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )
    spot_name: Mapped[str] = mapped_column(String(100), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (
        UniqueConstraint("trip_id", "display_order", name="uk_trip_segment_order"),
        Index("idx_trip_segment_trip_order", "trip_id", "display_order"),
        Index("idx_trip_segment_spot", "spot_id"),
        CheckConstraint("`display_order` > 0", name="ck_trip_segment_display_order_positive"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"},
    )


class TripStop(Base):
    __tablename__ = "TripStop"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    trip_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("Trip.id", onupdate="CASCADE", ondelete="CASCADE"),
        nullable=False,
    )
    segment_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("TripSegment.id", onupdate="CASCADE", ondelete="CASCADE"),
        nullable=True,
    )
    internal_point_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    internal_point_name: Mapped[str] = mapped_column(String(100), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
    checked_in: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    checked_in_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (
        UniqueConstraint("segment_id", "internal_point_id", name="uk_trip_stop_segment_internal_point"),
        UniqueConstraint("segment_id", "display_order", name="uk_trip_stop_segment_order"),
        Index("idx_trip_stop_trip_order", "trip_id", "display_order"),
        Index("idx_trip_stop_segment_order", "segment_id", "display_order"),
        CheckConstraint("`display_order` > 0", name="ck_trip_stop_display_order_positive"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"},
    )
