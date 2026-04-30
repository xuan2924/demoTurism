import asyncio
import csv
import json
import random
from pathlib import Path

from passlib.context import CryptContext
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine


BASE_DIR = Path(__file__).resolve().parent
SCHEMA_SQL_PATH = BASE_DIR / "schema.sql"
ID2NAME_CSV_PATH = BASE_DIR / "id2name.csv"

DB_HOST = "localhost"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = "123456"
DB_NAME = "trip"
DB_CHARSET = "utf8mb4"


TAGS_CANDIDATES = [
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
    "轻松随行",
]
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
TEST_USERS = [
    {
        "id": 1,
        "phone": "13800138000",
        "password": "test123456",
        "nickname": "旅行测试一号",
        "tag": ["自然风光", "摄影出片"],
        "visited_spots": [23, 169],
    },
    {
        "id": 2,
        "phone": "13900139000",
        "password": "test234567",
        "nickname": "旅行测试二号",
        "tag": ["美食探店", "城市漫游"],
        "visited_spots": [1, 12, 45],
    },
    {
        "id": 3,
        "phone": "13700137000",
        "password": "test345678",
        "nickname": "旅行测试三号",
        "tag": ["学习参观", "深度探索"],
        "visited_spots": [],
    },
]


def _build_urls() -> tuple[str, str]:
    server_url = (
        f"mysql+aiomysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/mysql?charset={DB_CHARSET}"
    )
    db_url = (
        f"mysql+aiomysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset={DB_CHARSET}"
    )
    return server_url, db_url


def _statements_from_schema_sql(sql_text: str) -> list[str]:
    lines: list[str] = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("--"):
            continue
        lines.append(line)

    joined = "\n".join(lines)
    parts = [p.strip() for p in joined.split(";")]
    stmts = []
    for p in parts:
        if not p:
            continue
        upper = p.upper()
        if upper.startswith("USE "):
            continue
        stmts.append(p)
    return stmts


async def ensure_schema(server_url: str, db_url: str) -> None:
    schema_sql = SCHEMA_SQL_PATH.read_text(encoding="utf-8")
    stmts = _statements_from_schema_sql(schema_sql)

    create_db_stmt = next(
        (s for s in stmts if s.upper().startswith("CREATE DATABASE")), None
    )
    create_table_stmts = [s for s in stmts if s.upper().startswith("CREATE TABLE")]

    if create_db_stmt is not None:
        server_engine = create_async_engine(server_url, echo=False)
        async with server_engine.begin() as conn:
            await conn.exec_driver_sql(create_db_stmt)
        await server_engine.dispose()

    if create_table_stmts:
        db_engine = create_async_engine(db_url, echo=False)
        async with db_engine.begin() as conn:
            for stmt in create_table_stmts:
                await conn.exec_driver_sql(stmt)
        await db_engine.dispose()


async def load_data(db_url: str) -> int:
    rng = random.Random(0)

    rows: list[dict] = []
    with ID2NAME_CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            k = rng.randint(1, 5)
            tags = rng.sample(TAGS_CANDIDATES, k=k)
            rating_avg = round(rng.uniform(0.0, 5.0), 1)
            if rating_avg < 0.0:
                rating_avg = 0.0
            if rating_avg > 5.0:
                rating_avg = 5.0

            rows.append(
                {
                    "id": int(r["id"]),
                    "name": r["name"],
                    "initial": r["initial"],
                    "rating_avg": rating_avg,
                    "rating_count": rng.randint(1, 500),
                    "tag": json.dumps(tags, ensure_ascii=False),
                    "description": r["description"],
                }
            )

    if not rows:
        return 0

    db_engine = create_async_engine(db_url, echo=False)
    async with db_engine.begin() as conn:
        await conn.execute(
            text(
                """
                INSERT INTO Navigation
                  (id, name, initial, rating_avg, rating_count, tag, description)
                VALUES
                  (:id, :name, :initial, :rating_avg, :rating_count, CAST(:tag AS JSON), :description)
                ON DUPLICATE KEY UPDATE
                  name = VALUES(name),
                  initial = VALUES(initial),
                  rating_avg = VALUES(rating_avg),
                  rating_count = VALUES(rating_count),
                  tag = VALUES(tag),
                  description = VALUES(description)
                """
            ),
            rows,
        )

    await db_engine.dispose()
    return len(rows)


async def load_test_users(db_url: str) -> int:
    rows = [
        {
            "id": user["id"],
            "phone": user["phone"],
            "password": pwd_context.hash(user["password"]),
            "nickname": user["nickname"],
            "tag": json.dumps(user["tag"], ensure_ascii=False) if user["tag"] else None,
            "visited_spots": json.dumps(user["visited_spots"], ensure_ascii=False),
        }
        for user in TEST_USERS
    ]

    db_engine = create_async_engine(db_url, echo=False)
    async with db_engine.begin() as conn:
        await conn.execute(
            text(
                """
                INSERT INTO User
                  (id, phone, password, nickname, tag, visited_spots)
                VALUES
                  (:id, :phone, :password, :nickname, CAST(:tag AS JSON), CAST(:visited_spots AS JSON))
                ON DUPLICATE KEY UPDATE
                  phone = VALUES(phone),
                  password = VALUES(password),
                  nickname = VALUES(nickname),
                  tag = VALUES(tag),
                  visited_spots = VALUES(visited_spots)
                """
            ),
            rows,
        )

    await db_engine.dispose()
    return len(rows)


async def main() -> None:
    server_url, db_url = _build_urls()
    await ensure_schema(server_url, db_url)
    n = await load_data(db_url)
    user_count = await load_test_users(db_url)
    print(f"loaded navigation rows: {n}")
    print(f"loaded test users: {user_count}")
    print("test user credentials:")
    for user in TEST_USERS:
        print(
            f"  phone={user['phone']}  password={user['password']}  nickname={user['nickname']}"
        )


if __name__ == "__main__":
    asyncio.run(main())

