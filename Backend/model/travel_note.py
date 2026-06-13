from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, DECIMAL, ForeignKey, Index, Integer, JSON, String, UniqueConstraint
from sqlalchemy.dialects.mysql import MEDIUMBLOB
from sqlalchemy.orm import Mapped, mapped_column

from Backend.utils.huffman import decode_text_from_binary, encode_text_to_binary

from .navigation import Base


class TravelNote(Base):
    __tablename__ = "TravelNote"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("User.id", onupdate="CASCADE", ondelete="CASCADE"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    cover_image: Mapped[str | None] = mapped_column(String(255), nullable=True, default=None)
    intro: Mapped[bytes] = mapped_column(MEDIUMBLOB, nullable=False)
    outro: Mapped[bytes] = mapped_column(MEDIUMBLOB, nullable=False)
    outro_video: Mapped[str | None] = mapped_column(String(255), nullable=True, default=None)
    rating_avg: Mapped[float] = mapped_column(DECIMAL(2, 1), nullable=False, server_default="0.0")
    rating_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    view_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (
        CheckConstraint("`rating_avg` >= 0.0 AND `rating_avg` <= 5.0", name="ck_travel_note_rating_avg_range"),
        CheckConstraint("`rating_count` >= 0", name="ck_travel_note_rating_count_ge0"),
        CheckConstraint("`view_count` >= 0", name="ck_travel_note_view_count_ge0"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"},
    )

    def set_intro_text(self, text: str) -> None:
        self.intro = encode_text_to_binary(text)

    def get_intro_text(self) -> str:
        return decode_text_from_binary(self.intro)

    def set_outro_text(self, text: str) -> None:
        self.outro = encode_text_to_binary(text)

    def get_outro_text(self) -> str:
        return decode_text_from_binary(self.outro)


class SpotReview(Base):
    __tablename__ = "SpotReview"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    travel_note_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("TravelNote.id", onupdate="CASCADE", ondelete="CASCADE"),
        nullable=False,
    )
    spot_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("Navigation.id", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )
    navigation_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("Navigation.id", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=True,
    )
    internal_point_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    internal_point_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[bytes] = mapped_column(MEDIUMBLOB, nullable=False)
    images: Mapped[object] = mapped_column(JSON, nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (
        UniqueConstraint("travel_note_id", "spot_id", "internal_point_id", name="uk_note_spot_internal"),
        UniqueConstraint("travel_note_id", "display_order", name="uk_note_order"),
        CheckConstraint("`display_order` > 0", name="ck_spot_review_display_order_positive"),
        CheckConstraint("`score` >= 1 AND `score` <= 5", name="ck_spot_review_score_range"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"},
    )

    def set_content_text(self, text: str) -> None:
        self.content = encode_text_to_binary(text)

    def get_content_text(self) -> str:
        return decode_text_from_binary(self.content)


class TravelNoteLike(Base):
    __tablename__ = "TravelNoteLike"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    travel_note_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("TravelNote.id", onupdate="CASCADE", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("User.id", onupdate="CASCADE", ondelete="CASCADE"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (
        UniqueConstraint("travel_note_id", "user_id", name="uk_travel_note_like_note_user"),
        Index("idx_travel_note_like_note", "travel_note_id"),
        Index("idx_travel_note_like_user", "user_id"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"},
    )


class TravelNoteRating(Base):
    __tablename__ = "TravelNoteRating"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    travel_note_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("TravelNote.id", onupdate="CASCADE", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("User.id", onupdate="CASCADE", ondelete="CASCADE"),
        nullable=False,
    )
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (
        UniqueConstraint("travel_note_id", "user_id", name="uk_travel_note_rating_note_user"),
        CheckConstraint("`score` >= 1 AND `score` <= 5", name="ck_travel_note_rating_score_range"),
        Index("idx_travel_note_rating_note", "travel_note_id"),
        Index("idx_travel_note_rating_user", "user_id"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"},
    )
