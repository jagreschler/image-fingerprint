from pathlib import Path

import pytest
from PIL import Image

from image_fingerprint.commands.compare_fingerprints import (
    DEFAULT_THRESHOLD,
    CompareFingerprints,
)
from image_fingerprint.commands.fingerprint_extra_hashes import FingerprintExtraHashes
from image_fingerprint.commands.fingerprint_image import FingerprintImage
from image_fingerprint.commands.group_photos import GroupPhotos
from image_fingerprint.value_objects.grouped_photo import GroupedPhoto
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint
from tests.image_builders import save_checkerboard, save_cropped_resize


def test_a_borderline_pair_that_disagrees_is_not_grouped(tmp_path: Path) -> None:
    folder = _pair(tmp_path, margin_y=4)
    assert _distances(folder) == (8, 31, 36)
    rows = _group(folder)
    assert [row.group for row in rows] == [1, 2]


def test_a_borderline_pair_that_agrees_is_grouped(tmp_path: Path) -> None:
    folder = _pair(tmp_path, margin_y=28)
    assert _distances(folder) == (8, 5, 6)
    rows = _group(folder)
    assert [row.group for row in rows] == [1, 1]


def test_a_clear_phash_match_is_grouped(tmp_path: Path) -> None:
    folder = _pair(tmp_path, margin_y=15)
    assert _distances(folder) == (6, 9, 10)
    rows = _group(folder)
    assert [row.group for row in rows] == [1, 1]


def test_a_clear_match_does_not_read_the_other_hashes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    save_checkerboard(folder / "a.jpg", size=32)
    save_checkerboard(folder / "b.jpg", size=32)
    calls: list[str] = []

    def record(self: FingerprintExtraHashes, *, path: str) -> tuple[str, str]:
        calls.append(path)
        return "0" * 16, "0" * 16

    monkeypatch.setattr(FingerprintExtraHashes, "call", record)
    rows = _group(folder)
    assert [row.group for row in rows] == [1, 1]
    assert calls == []


def test_each_file_is_hashed_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = save_checkerboard(tmp_path / "a.jpg", size=32)
    opens: list[str] = []
    real_open = Image.open

    def counting(file: object, *args: object, **kwargs: object) -> object:
        opens.append(str(file))
        return real_open(file, *args, **kwargs)

    monkeypatch.setattr(
        "image_fingerprint.commands.fingerprint_extra_hashes.Image.open",
        counting,
    )
    command = FingerprintExtraHashes()
    command.call(path=str(path))
    command.call(path=str(path))
    assert len(opens) == 1


def _pair(tmp_path: Path, *, margin_y: int) -> Path:
    folder = tmp_path / "photos"
    folder.mkdir()
    original = save_checkerboard(folder / "a.jpg", size=128, block=8)
    save_cropped_resize(original, folder / "b.jpg", margin_y=margin_y)
    return folder


def _distances(folder: Path) -> tuple[int, int, int]:
    compare = CompareFingerprints()
    left = FingerprintImage().call(path=str(folder / "a.jpg"))
    right = FingerprintImage().call(path=str(folder / "b.jpg"))
    phash_distance = compare.call(
        first=left,
        second=right,
        threshold=DEFAULT_THRESHOLD,
    ).distance
    extras = FingerprintExtraHashes()
    left_dhash, left_ahash = extras.call(path=str(folder / "a.jpg"))
    right_dhash, right_ahash = extras.call(path=str(folder / "b.jpg"))
    dhash_distance = compare.call(first=left_dhash, second=right_dhash).distance
    ahash_distance = compare.call(first=left_ahash, second=right_ahash).distance
    return phash_distance, dhash_distance, ahash_distance


def _group(folder: Path) -> tuple[GroupedPhoto, ...]:
    photos = _photos(folder)
    command = GroupPhotos()
    return command.call(photos=photos, threshold=DEFAULT_THRESHOLD, folder=str(folder))


def _photos(folder: Path) -> tuple[PhotoFingerprint, ...]:
    command = FingerprintImage()
    photos: list[PhotoFingerprint] = []
    for path in sorted(folder.glob("*.jpg")):
        fingerprint = command.call(path=str(path))
        photo = PhotoFingerprint(path=path.name, fingerprint=fingerprint)
        photos.append(photo)
    return tuple(photos)
