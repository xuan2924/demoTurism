from __future__ import annotations

from datetime import datetime
from pathlib import Path

from fastapi import UploadFile


COMMENT_VIDEO_DIR = Path(__file__).resolve().parents[2] / "Database" / "comment-video"
MAX_TRAVEL_NOTE_VIDEO_SIZE_BYTES = 100 * 1024 * 1024


def ensure_comment_video_dir(output_dir: Path | None = None) -> Path:
    target_dir = output_dir or COMMENT_VIDEO_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    return target_dir


def format_video_timestamp(timestamp: datetime) -> str:
    return timestamp.strftime("%Y%m%d%H%M%S")


def build_travel_note_video_filename(timestamp: datetime, user_id: int, order: int) -> str:
    return f"{format_video_timestamp(timestamp)}-{user_id}-{order}.mp4"


def get_next_video_order(output_dir: Path, timestamp: datetime, user_id: int) -> int:
    prefix = f"{format_video_timestamp(timestamp)}-{user_id}-"
    return sum(1 for path in output_dir.glob(f"{prefix}*.mp4") if path.is_file()) + 1


def _validate_video_meta(file: UploadFile) -> None:
    filename = (file.filename or "").strip()
    if not filename:
        raise ValueError("未上传文件")

    if not filename.lower().endswith(".mp4"):
        raise ValueError("仅支持上传 mp4 视频")

    content_type = (file.content_type or "").strip().lower()
    if content_type and "mp4" not in content_type:
        raise ValueError("仅支持上传 mp4 视频")


async def save_uploaded_travel_note_video(
    file: UploadFile,
    *,
    user_id: int,
    timestamp: datetime | None = None,
    output_dir: Path | None = None,
) -> str:
    _validate_video_meta(file)

    video_bytes = await file.read()
    if not video_bytes:
        raise ValueError("未上传文件")

    if len(video_bytes) > MAX_TRAVEL_NOTE_VIDEO_SIZE_BYTES:
        raise ValueError("视频不能超过100MB")

    target_timestamp = timestamp or datetime.now()
    target_dir = ensure_comment_video_dir(output_dir)
    order = get_next_video_order(target_dir, target_timestamp, user_id)
    target_path = target_dir / build_travel_note_video_filename(target_timestamp, user_id, order)
    target_path.write_bytes(video_bytes)
    return f"/comment-video/{target_path.name}"
