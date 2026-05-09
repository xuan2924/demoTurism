from __future__ import annotations

from datetime import datetime
from io import BytesIO
from pathlib import Path

from fastapi import UploadFile
from PIL import Image, UnidentifiedImageError


COMMENT_IMAGE_DIR = Path(__file__).resolve().parents[2] / "Database" / "comment-img"


def ensure_comment_image_dir(output_dir: Path | None = None) -> Path:
    target_dir = output_dir or COMMENT_IMAGE_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    return target_dir


def format_image_timestamp(timestamp: datetime) -> str:
    return timestamp.strftime("%Y%m%d%H%M%S")


def build_travel_note_image_filename(timestamp: datetime, user_id: int, order: int) -> str:
    return f"{format_image_timestamp(timestamp)}-{user_id}-{order}.jpg"


def get_next_image_order(output_dir: Path, timestamp: datetime, user_id: int) -> int:
    prefix = f"{format_image_timestamp(timestamp)}-{user_id}-"
    return sum(1 for path in output_dir.glob(f"{prefix}*.jpg") if path.is_file()) + 1


def save_travel_note_image_bytes(
    image_bytes: bytes,
    *,
    user_id: int,
    order: int,
    timestamp: datetime | None = None,
    output_dir: Path | None = None,
) -> Path:
    if not image_bytes:
        raise ValueError("未上传文件")

    target_timestamp = timestamp or datetime.now()
    target_dir = ensure_comment_image_dir(output_dir)
    target_path = target_dir / build_travel_note_image_filename(target_timestamp, user_id, order)

    try:
        with Image.open(BytesIO(image_bytes)) as image:
            converted = image.convert("RGB")
            converted.save(target_path, format="JPEG", quality=90)
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("文件类型不支持") from exc

    return target_path


async def save_uploaded_travel_note_image(
    file: UploadFile,
    *,
    user_id: int,
    usage: str | None = None,
    timestamp: datetime | None = None,
    output_dir: Path | None = None,
) -> str:
    del usage
    image_bytes = await file.read()
    target_timestamp = timestamp or datetime.now()
    target_dir = ensure_comment_image_dir(output_dir)
    order = get_next_image_order(target_dir, target_timestamp, user_id)
    saved_path = save_travel_note_image_bytes(
        image_bytes,
        user_id=user_id,
        order=order,
        timestamp=target_timestamp,
        output_dir=target_dir,
    )
    return f"/comment-img/{saved_path.name}"
