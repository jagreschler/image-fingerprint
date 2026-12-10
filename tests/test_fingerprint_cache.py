import os
import sqlite3
from pathlib import Path

import imagehash
import pytest
from PIL import Image

from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from image_fingerprint.commands.fingerprint_extra_hashes import FingerprintExtraHashes
from image_fingerprint.commands.fingerprint_image import FingerprintImage
from image_fingerprint.commands.move_file import MoveFile
from tests.image_builders import save_checkerboard


def test_a_second_run_does_not_decode_an_unchanged_photo(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    photo = save_checkerboard(tmp_path / "a.jpg", size=32)
    calls = _count_phash(monkeypatch)
    first = FingerprintImage().call(path=str(photo))
    second = FingerprintImage().call(path=str(photo))
    assert second == first
    assert calls[0] == 1


def test_a_new_mtime_is_recomputed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    photo = save_checkerboard(tmp_path / "a.jpg", size=32)
    calls = _count_phash(monkeypatch)
    first = FingerprintImage().call(path=str(photo))
    os.utime(photo, ns=(5_000, 5_000))
    second = FingerprintImage().call(path=str(photo))
    assert second == first
    assert calls[0] == 2


def test_a_new_size_is_recomputed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    photo = save_checkerboard(tmp_path / "a.jpg", size=32)
    calls = _count_phash(monkeypatch)
    FingerprintImage().call(path=str(photo))
    recorded = photo.stat().st_mtime_ns
    other = save_checkerboard(tmp_path / "other.jpg", size=16)
    photo.write_bytes(other.read_bytes())
    os.utime(photo, ns=(recorded, recorded))
    FingerprintImage().call(path=str(photo))
    assert calls[0] == 2


def test_a_moved_file_keeps_its_cache_hit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = save_checkerboard(tmp_path / "a.jpg", size=32)
    destination = tmp_path / "moved.jpg"
    calls = _count_phash(monkeypatch)
    first = FingerprintImage().call(path=str(source))
    MoveFile().call(source=source, destination=destination)
    second = FingerprintImage().call(path=str(destination))
    assert second == first
    assert calls[0] == 1


def test_a_corrupt_cache_is_rebuilt(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    photo = save_checkerboard(tmp_path / "a.jpg", size=32)
    cache = Path(os.environ["IMAGE_FINGERPRINT_CACHE"])
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_bytes(b"this is not a database")
    calls = _count_phash(monkeypatch)
    first = FingerprintImage().call(path=str(photo))
    second = FingerprintImage().call(path=str(photo))
    assert len(first) == 16
    assert second == first
    assert calls[0] == 1


def test_a_full_batch_is_visible_before_the_cache_closes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("image_fingerprint.repositories.fingerprint_cache.COMMIT_EVERY", 2)
    first = save_checkerboard(tmp_path / "a.jpg", size=32)
    second = save_checkerboard(tmp_path / "b.jpg", size=16)
    cache_path = os.environ["IMAGE_FINGERPRINT_CACHE"]
    FingerprintImage().call(path=str(first))
    assert _stored_rows(cache_path) == 0
    FingerprintImage().call(path=str(second))
    assert _stored_rows(cache_path) == 2


def test_rows_are_committed_when_the_cache_closes(tmp_path: Path) -> None:
    photo = save_checkerboard(tmp_path / "a.jpg", size=32)
    FingerprintImage().call(path=str(photo))
    cache_path = os.environ["IMAGE_FINGERPRINT_CACHE"]
    assert _stored_rows(cache_path) == 0
    FingerprintCache.close_current()
    assert _stored_rows(cache_path) == 1


def test_extra_hashes_are_read_from_the_cache(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    photo = save_checkerboard(tmp_path / "a.jpg", size=32)
    opens = _count_opens(monkeypatch)
    first = FingerprintExtraHashes().call(path=str(photo))
    second = FingerprintExtraHashes().call(path=str(photo))
    assert second == first
    assert opens[0] == 1


def _stored_rows(cache_path: str) -> int:
    with sqlite3.connect(cache_path) as connection:
        row = connection.execute("SELECT COUNT(*) FROM fingerprints").fetchone()
    if row is None:
        return 0
    return int(row[0])


def _count_phash(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    calls = [0]
    real = imagehash.phash

    def counting(image: object, *args: object, **kwargs: object) -> object:
        calls[0] += 1
        return real(image, *args, **kwargs)

    monkeypatch.setattr("image_fingerprint.commands.fingerprint_image.imagehash.phash", counting)
    return calls


def _count_opens(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    opens = [0]
    real_open = Image.open

    def counting(file: object, *args: object, **kwargs: object) -> object:
        opens[0] += 1
        return real_open(file, *args, **kwargs)

    monkeypatch.setattr(
        "image_fingerprint.commands.fingerprint_extra_hashes.Image.open",
        counting,
    )
    return opens
