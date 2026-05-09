from __future__ import annotations

from sqlalchemy import (
    JSON,
    CHAR,
    DECIMAL,
    BigInteger,
    CheckConstraint,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Navigation(Base):
    __tablename__ = "Navigation"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(16), nullable=False)
    initial: Mapped[str] = mapped_column(CHAR(1), nullable=False)
    rating_avg: Mapped[float] = mapped_column(DECIMAL(2, 1), nullable=False, server_default="0.0")
    rating_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    tag: Mapped[object] = mapped_column(JSON, nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)

    __table_args__ = (
        UniqueConstraint("name", name="uk_navigation_name"),
        CheckConstraint("`initial` >= 'A' AND `initial` <= 'Z'", name="ck_navigation_initial_az"),
        CheckConstraint("`rating_avg` >= 0.0 AND `rating_avg` <= 5.0", name="ck_navigation_rating_avg_range"),
        CheckConstraint("`rating_count` >= 0", name="ck_navigation_rating_count_ge0"),
        CheckConstraint(
            """
            JSON_VALID(`tag`)
            AND JSON_TYPE(`tag`) = 'ARRAY'
            AND JSON_SCHEMA_VALID(
              '{
                "type": "array",
                "minItems": 1,
                "items": {
                  "type": "string",
                  "enum": [
                    "自然风光",
                    "人文历史",
                    "城市漫游",
                    "休闲放松",
                    "亲子出游",
                    "美食探店",
                    "购物逛街",
                    "运动健身",
                    "观光打卡",
                    "摄影出片",
                    "学习参观",
                    "娱乐体验",
                    "社交聚会",
                    "深度探索",
                    "轻松随行"
                  ]
                }
              }',
              `tag`
            )
            """,
            name="ck_navigation_tag_json_schema",
        ),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"},
    )

