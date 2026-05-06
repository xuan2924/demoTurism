from __future__ import annotations

from datetime import datetime
from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image

from Backend.utils.travel_note_images import save_travel_note_image_bytes


def _make_png_bytes(color: tuple[int, int, int] = (120, 160, 210)) -> bytes:
    image = Image.new("RGB", (16, 10), color=color)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def test_save_travel_note_image_bytes_converts_to_jpg_and_uses_expected_name(tmp_path: Path):
    output_path = save_travel_note_image_bytes(
        _make_png_bytes(),
        user_id=10001,
        order=2,
        timestamp=datetime(2026, 5, 6, 18, 20, 0),
        output_dir=tmp_path,
    )

    assert output_path.name == "20260506182000-10001-2.jpg"
    assert output_path.suffix == ".jpg"
    assert output_path.exists()

    with Image.open(output_path) as saved_image:
        assert saved_image.format == "JPEG"
