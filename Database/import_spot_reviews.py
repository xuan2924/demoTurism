from __future__ import annotations

import argparse
import asyncio
import json
import math
import shutil
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from passlib.context import CryptContext
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from Backend.utils.huffman import encode_text_to_binary
from Database.db_init import _build_urls, _fetch_table_columns

COMMENT_IMAGE_DIR = PROJECT_ROOT / "Database" / "comment-img"
DEFAULT_SPOT_ROOT = PROJECT_ROOT / "Data" / "spot"
DEFAULT_START_SPOT = 1
DEFAULT_END_SPOT = 10
IMPORT_NOTE_ID_BASE = 900_000_000_000
IMPORT_REVIEW_ID_BASE = 910_000_000_000
IMPORT_ID_SPOT_FACTOR = 100_000
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@dataclass(frozen=True)
class ImportIds:
    travel_note_id: int
    spot_review_id: int


@dataclass(frozen=True)
class PreparedImport:
    users: list[dict[str, Any]]
    notes: list[dict[str, Any]]
    reviews: list[dict[str, Any]]
    copied_images: int
    spot_id: int


def build_import_ids(spot_id: int, review_id: int) -> ImportIds:
    offset = spot_id * IMPORT_ID_SPOT_FACTOR + review_id
    return ImportIds(
        travel_note_id=IMPORT_NOTE_ID_BASE + offset,
        spot_review_id=IMPORT_REVIEW_ID_BASE + offset,
    )


def normalize_score(value: Any) -> int:
    try:
        number = float(value)
    except (TypeError, ValueError):
        number = 1

    rounded = int(math.floor(number + 0.5))
    return max(1, min(5, rounded))


def to_comment_image_url(source_path: Path, spot_id: int, review_id: int) -> str:
    return f"/comment-img/import-spot-{spot_id}-review-{review_id}-{source_path.name}"


def spot_dirs_for_range(spot_root: Path, start: int, end: int) -> list[Path]:
    if start <= 0 or end <= 0:
        raise ValueError("start and end must be positive")
    if start > end:
        raise ValueError("start must be less than or equal to end")
    return [spot_root / f"spot_{spot_id}" for spot_id in range(start, end + 1)]


def _resolve_spot_dir(spot_dir: Path) -> Path:
    if (spot_dir / "all_reviews.json").is_file():
        return spot_dir

    nested = spot_dir / spot_dir.name
    if (nested / "all_reviews.json").is_file():
        return nested

    return spot_dir


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Import local scenic spot review folders into TravelNote and SpotReview tables."
    )
    parser.add_argument(
        "--spot-dir",
        type=Path,
        default=None,
        help="Import one folder containing all_reviews.json. If omitted, imports --start through --end under --spot-root.",
    )
    parser.add_argument(
        "--spot-root",
        type=Path,
        default=DEFAULT_SPOT_ROOT,
        help="Root folder containing spot_1, spot_2, ... folders.",
    )
    parser.add_argument(
        "--start",
        type=int,
        default=DEFAULT_START_SPOT,
        help="First spot number to import when --spot-dir is omitted.",
    )
    parser.add_argument(
        "--end",
        type=int,
        default=DEFAULT_END_SPOT,
        help="Last spot number to import when --spot-dir is omitted.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional max number of reviews to import, useful for a small local smoke test.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Parse and prepare rows without writing to MySQL.",
    )
    return parser.parse_args()


def _utcnow_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _parse_date(value: Any) -> datetime:
    if isinstance(value, str) and value.strip():
        try:
            return datetime.fromisoformat(value.strip())
        except ValueError:
            pass
    return _utcnow_naive()


def _safe_nickname(value: Any, user_id: int) -> str:
    nickname = str(value or "").strip() or f"导入用户{user_id}"
    return nickname[:16]


def _synthetic_phone(user_id: int) -> str:
    return f"8{int(user_id) % 10_000_000_000:010d}"


def _load_reviews_payload(spot_dir: Path) -> tuple[int, list[dict[str, Any]]]:
    reviews_path = spot_dir / "all_reviews.json"
    if not reviews_path.is_file():
        raise FileNotFoundError(f"Missing all_reviews.json: {reviews_path}")

    payload = json.loads(reviews_path.read_text(encoding="utf-8"))
    reviews = payload.get("reviews")
    if not isinstance(reviews, list):
        raise ValueError("all_reviews.json must contain a reviews array")

    spot_id = payload.get("spot_id")
    if spot_id is None:
        name = spot_dir.name
        if name.startswith("spot_"):
            spot_id = name.removeprefix("spot_")
    try:
        normalized_spot_id = int(spot_id)
    except (TypeError, ValueError) as exc:
        raise ValueError("Unable to determine spot_id from all_reviews.json or folder name") from exc

    return normalized_spot_id, reviews


def _find_local_image(spot_dir: Path, raw_path: Any) -> Path | None:
    if not isinstance(raw_path, str) or not raw_path.strip():
        return None

    normalized = raw_path.replace("\\", "/")
    candidate = Path(normalized)
    if candidate.is_absolute() and candidate.is_file():
        return candidate

    direct = spot_dir / normalized
    if direct.is_file():
        return direct

    marker = "/scenic_spots/"
    if marker in normalized:
        tail = normalized.split(marker, 1)[1].split("/", 1)
        if len(tail) == 2:
            without_scenic_prefix = spot_dir / tail[1]
            if without_scenic_prefix.is_file():
                return without_scenic_prefix

    by_name = spot_dir / "images" / Path(normalized).name
    if by_name.is_file():
        return by_name

    return None


def _copy_cover_image(spot_dir: Path, spot_id: int, output_dir: Path) -> str | None:
    cover_source = spot_dir / "index.jpg"
    if not cover_source.is_file():
        return None

    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / f"import-spot-{spot_id}-index{cover_source.suffix.lower()}"
    shutil.copy2(cover_source, target)
    return f"/comment-img/{target.name}"


def _copy_review_images(
    *,
    spot_dir: Path,
    output_dir: Path,
    spot_id: int,
    review_id: int,
    raw_images: Any,
) -> tuple[list[str], int]:
    if not isinstance(raw_images, list):
        return [], 0

    output_dir.mkdir(parents=True, exist_ok=True)
    urls: list[str] = []
    copied = 0
    for raw_image in raw_images:
        source = _find_local_image(spot_dir, raw_image)
        if source is None:
            continue
        url = to_comment_image_url(source, spot_id, review_id)
        shutil.copy2(source, output_dir / Path(url).name)
        urls.append(url)
        copied += 1

    return urls, copied


def prepare_import(
    spot_dir: Path,
    *,
    spot_name: str | None = None,
    output_dir: Path = COMMENT_IMAGE_DIR,
    limit: int | None = None,
    copy_assets: bool = True,
) -> PreparedImport:
    spot_dir = _resolve_spot_dir(spot_dir.resolve())
    spot_id, reviews = _load_reviews_payload(spot_dir)
    if limit is not None:
        reviews = reviews[:limit]

    cover_image = _copy_cover_image(spot_dir, spot_id, output_dir) if copy_assets else None
    users_by_id: dict[int, dict[str, Any]] = {}
    notes: list[dict[str, Any]] = []
    review_rows: list[dict[str, Any]] = []
    copied_images = 0
    password_hash = pwd_context.hash("import123456")

    for review in reviews:
        review_id = int(review["id"])
        user_id = int(review["user_id"])
        created_at = _parse_date(review.get("time"))
        title_spot_name = spot_name or f"景点{spot_id}"
        ids = build_import_ids(spot_id, review_id)

        users_by_id.setdefault(
            user_id,
            {
                "id": user_id,
                "phone": _synthetic_phone(user_id),
                "password": password_hash,
                "nickname": _safe_nickname(review.get("name"), user_id),
                "tag": json.dumps([], ensure_ascii=False),
                "visited_spots": json.dumps([spot_id], ensure_ascii=False),
                "created_at": created_at,
                "updated_at": created_at,
            },
        )

        if copy_assets:
            image_urls, image_count = _copy_review_images(
                spot_dir=spot_dir,
                output_dir=output_dir,
                spot_id=spot_id,
                review_id=review_id,
                raw_images=review.get("img_list"),
            )
        else:
            image_urls, image_count = [], 0
        copied_images += image_count

        note_cover = image_urls[0] if image_urls else cover_image
        notes.append(
            {
                "id": ids.travel_note_id,
                "user_id": user_id,
                "title": f"{title_spot_name}游记 {review_id}",
                "cover_image": note_cover,
                "intro": encode_text_to_binary(f"来自{title_spot_name}的导入游记。"),
                "outro": encode_text_to_binary("以上内容来自本地景点数据导入。"),
                "created_at": created_at,
            }
        )
        review_rows.append(
            {
                "id": ids.spot_review_id,
                "travel_note_id": ids.travel_note_id,
                "spot_id": spot_id,
                "score": normalize_score(review.get("score")),
                "content": encode_text_to_binary(str(review.get("content") or "暂无正文")),
                "images": json.dumps(image_urls, ensure_ascii=False),
                "display_order": 1,
                "created_at": created_at,
                "updated_at": created_at,
            }
        )

    return PreparedImport(
        users=list(users_by_id.values()),
        notes=notes,
        reviews=review_rows,
        copied_images=copied_images,
        spot_id=spot_id,
    )


async def _fetch_spot_name(conn, spot_id: int) -> str:
    result = await conn.execute(
        text("SELECT name FROM Navigation WHERE id = :spot_id"),
        {"spot_id": spot_id},
    )
    row = result.first()
    if row is None:
        raise LookupError(f"Navigation spot_id={spot_id} does not exist. Run Database/db_init.py first.")
    return str(row[0])


async def _recalculate_spot_rating(conn, spot_id: int) -> None:
    navigation_columns = await _fetch_table_columns(conn, "Navigation")
    if "rating_total" in navigation_columns:
        await conn.execute(
            text(
                """
                UPDATE Navigation AS n
                JOIN (
                  SELECT
                    :spot_id AS spot_id,
                    COALESCE(SUM(score), 0) AS rating_total,
                    COUNT(*) AS rating_count
                  FROM SpotReview
                  WHERE spot_id = :spot_id
                ) AS agg
                  ON agg.spot_id = n.id
                SET
                  n.rating_total = agg.rating_total,
                  n.rating_count = agg.rating_count,
                  n.rating_avg = CASE
                    WHEN agg.rating_count <= 0 THEN 0.0
                    ELSE ROUND(agg.rating_total / agg.rating_count, 1)
                  END
                WHERE n.id = :spot_id
                """
            ),
            {"spot_id": spot_id},
        )
        return

    await conn.execute(
        text(
            """
            UPDATE Navigation AS n
            JOIN (
              SELECT
                :spot_id AS spot_id,
                COUNT(*) AS rating_count,
                COALESCE(ROUND(AVG(score), 1), 0.0) AS rating_avg
              FROM SpotReview
              WHERE spot_id = :spot_id
            ) AS agg
              ON agg.spot_id = n.id
            SET
              n.rating_count = agg.rating_count,
              n.rating_avg = agg.rating_avg
            WHERE n.id = :spot_id
            """
        ),
        {"spot_id": spot_id},
    )


async def import_spot_reviews(spot_dir: Path, *, limit: int | None = None, dry_run: bool = False) -> PreparedImport:
    _, db_url = _build_urls()
    engine = create_async_engine(db_url, echo=False)
    try:
        async with engine.begin() as conn:
            spot_dir = _resolve_spot_dir(spot_dir)
            spot_id, _ = _load_reviews_payload(spot_dir)
            spot_name = await _fetch_spot_name(conn, spot_id)
            prepared = prepare_import(spot_dir, spot_name=spot_name, limit=limit, copy_assets=not dry_run)

            if dry_run:
                return prepared

            if prepared.users:
                await conn.execute(
                    text(
                        """
                        INSERT INTO User
                          (id, phone, password, nickname, tag, visited_spots, created_at, updated_at)
                        VALUES
                          (:id, :phone, :password, :nickname, CAST(:tag AS JSON), CAST(:visited_spots AS JSON), :created_at, :updated_at)
                        ON DUPLICATE KEY UPDATE
                          id = id
                        """
                    ),
                    prepared.users,
                )

            if prepared.notes:
                await conn.execute(
                    text(
                        """
                        INSERT INTO TravelNote
                          (id, user_id, title, cover_image, intro, outro, created_at)
                        VALUES
                          (:id, :user_id, :title, :cover_image, :intro, :outro, :created_at)
                        ON DUPLICATE KEY UPDATE
                          user_id = VALUES(user_id),
                          title = VALUES(title),
                          cover_image = VALUES(cover_image),
                          intro = VALUES(intro),
                          outro = VALUES(outro),
                          created_at = VALUES(created_at)
                        """
                    ),
                    prepared.notes,
                )

            if prepared.reviews:
                await conn.execute(
                    text(
                        """
                        INSERT INTO SpotReview
                          (id, travel_note_id, spot_id, score, content, images, display_order, created_at, updated_at)
                        VALUES
                          (:id, :travel_note_id, :spot_id, :score, :content, CAST(:images AS JSON), :display_order, :created_at, :updated_at)
                        ON DUPLICATE KEY UPDATE
                          travel_note_id = VALUES(travel_note_id),
                          spot_id = VALUES(spot_id),
                          score = VALUES(score),
                          content = VALUES(content),
                          images = VALUES(images),
                          display_order = VALUES(display_order),
                          created_at = VALUES(created_at),
                          updated_at = VALUES(updated_at)
                        """
                    ),
                    prepared.reviews,
                )

            await _recalculate_spot_rating(conn, prepared.spot_id)
            return prepared
    finally:
        await engine.dispose()


async def _async_main() -> None:
    args = _parse_args()
    action = "prepared" if args.dry_run else "imported"
    spot_dirs = [args.spot_dir] if args.spot_dir is not None else spot_dirs_for_range(args.spot_root, args.start, args.end)

    total_users = 0
    total_notes = 0
    total_reviews = 0
    total_copied_images = 0
    for spot_dir in spot_dirs:
        prepared = await import_spot_reviews(spot_dir, limit=args.limit, dry_run=args.dry_run)
        total_users += len(prepared.users)
        total_notes += len(prepared.notes)
        total_reviews += len(prepared.reviews)
        total_copied_images += prepared.copied_images
        print(
            f"{action} {spot_dir}: spot_id={prepared.spot_id}, "
            f"users={len(prepared.users)}, notes={len(prepared.notes)}, "
            f"reviews={len(prepared.reviews)}, copied_images={prepared.copied_images}"
        )

    print(
        f"{action} total: spots={len(spot_dirs)}, users={total_users}, "
        f"notes={total_notes}, reviews={total_reviews}, copied_images={total_copied_images}"
    )


if __name__ == "__main__":
    asyncio.run(_async_main())
