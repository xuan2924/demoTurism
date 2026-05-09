from pathlib import Path
import shutil

from Database.import_spot_reviews import (
    DEFAULT_SPOT_ROOT,
    _find_local_image,
    _resolve_spot_dir,
    build_import_ids,
    spot_dirs_for_range,
    normalize_score,
    to_comment_image_url,
)


def test_normalize_score_rounds_half_up_and_clamps_to_database_range():
    assert normalize_score(1.2) == 1
    assert normalize_score(2.5) == 3
    assert normalize_score(6.8) == 5
    assert normalize_score(-1) == 1


def test_build_import_ids_are_deterministic_and_separated_from_seed_ids():
    ids = build_import_ids(spot_id=1, review_id=7)

    assert ids.travel_note_id == 900000100007
    assert ids.spot_review_id == 910000100007


def test_to_comment_image_url_uses_stable_import_prefix():
    source = Path("C:/Users/example/Downloads/spot_1/spot_1/images/0_0.jpg")

    assert to_comment_image_url(source, spot_id=1, review_id=7) == "/comment-img/import-spot-1-review-7-0_0.jpg"


def test_find_local_image_strips_github_scenic_spot_prefix():
    test_dir = Path(".pytest-local") / "github-spot-prefix"
    shutil.rmtree(test_dir, ignore_errors=True)
    image = test_dir / "reviews" / "review_0" / "images" / "0_0.jpg"
    image.parent.mkdir(parents=True)
    image.write_bytes(b"fake")

    try:
        found = _find_local_image(
            test_dir,
            "data/scenic_spots/spot_1/reviews/review_0/images/0_0.jpg",
        )

        assert found == image
    finally:
        shutil.rmtree(test_dir, ignore_errors=True)


def test_default_spot_root_uses_data_spot_folder():
    assert DEFAULT_SPOT_ROOT.parts[-2:] == ("Data", "spot")


def test_spot_dirs_for_range_defaults_to_spot_1_through_spot_10():
    spot_dirs = spot_dirs_for_range(DEFAULT_SPOT_ROOT, 1, 10)

    assert spot_dirs[0].parts[-3:] == ("Data", "spot", "spot_1")
    assert spot_dirs[-1].parts[-3:] == ("Data", "spot", "spot_10")
    assert len(spot_dirs) == 10


def test_resolve_spot_dir_accepts_nested_duplicate_spot_folder():
    outer = Path(".pytest-local") / "nested-spot" / "spot_1"
    inner = outer / "spot_1"
    shutil.rmtree(outer.parent, ignore_errors=True)
    inner.mkdir(parents=True)
    (inner / "all_reviews.json").write_text('{"spot_id": 1, "reviews": []}', encoding="utf-8")

    try:
        assert _resolve_spot_dir(outer) == inner
    finally:
        shutil.rmtree(outer.parent, ignore_errors=True)
