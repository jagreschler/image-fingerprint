from pathlib import Path

import pytest

from image_fingerprint.commands.collect_photo_fingerprints import (
    CollectPhotoFingerprints,
)
from image_fingerprint.commands.fingerprint_image import FingerprintImage
from tests.image_builders import save_checkerboard


def test_fingerprints_each_listed_photo(tmp_path: Path) -> None:
    image_path = save_checkerboard(tmp_path / "good.jpg")
    fingerprint_command = FingerprintImage()
    expected = fingerprint_command.call(path=str(image_path))
    command = CollectPhotoFingerprints()
    photos = command.call(folder=str(tmp_path), paths=("good.jpg",))
    assert len(photos) == 1
    assert photos[0].path == "good.jpg"
    assert photos[0].fingerprint == expected


def test_unreadable_jpeg_is_skipped_with_one_warning(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    save_checkerboard(tmp_path / "good.jpg")
    (tmp_path / "notes.jpg").write_text("not a picture", encoding="utf-8")
    command = CollectPhotoFingerprints()
    photos = command.call(folder=str(tmp_path), paths=("good.jpg", "notes.jpg"))
    captured = capsys.readouterr()
    warning = captured.err.strip()
    assert [photo.path for photo in photos] == ["good.jpg"]
    assert warning != ""
    assert "\n" not in warning
    assert "notes.jpg" in warning
    assert "Traceback" not in captured.err
