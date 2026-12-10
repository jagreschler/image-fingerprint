from io import StringIO
from pathlib import Path

from image_fingerprint.commands.collect_photo_fingerprints import (
    CollectPhotoFingerprints,
)
from image_fingerprint.commands.fingerprint_image import FingerprintImage
from image_fingerprint.presenters.fingerprint_progress import FingerprintProgress
from tests.image_builders import save_checkerboard


class _Stream(StringIO):
    def __init__(self, *, tty: bool) -> None:
        super().__init__()
        self._tty = tty

    def isatty(self) -> bool:
        return self._tty


def test_a_tty_shows_the_final_count_and_cache_hits(tmp_path: Path) -> None:
    cached = save_checkerboard(tmp_path / "cached.jpg", size=32)
    save_checkerboard(tmp_path / "fresh.jpg", size=16)
    FingerprintImage().call(path=str(cached))
    stream = _Stream(tty=True)
    CollectPhotoFingerprints().call(
        folder=str(tmp_path),
        paths=("cached.jpg", "fresh.jpg"),
        stream=stream,
        clock=lambda: 0.0,
    )
    assert stream.getvalue().endswith("\rFingerprinting 2 of 2 (1 from cache)\n")


def test_a_non_tty_stream_stays_empty(tmp_path: Path) -> None:
    save_checkerboard(tmp_path / "a.jpg", size=32)
    stream = _Stream(tty=False)
    CollectPhotoFingerprints().call(
        folder=str(tmp_path),
        paths=("a.jpg",),
        stream=stream,
        clock=lambda: 0.0,
    )
    assert stream.getvalue() == ""


def test_a_skip_message_is_on_its_own_line(tmp_path: Path) -> None:
    save_checkerboard(tmp_path / "good.jpg", size=32)
    (tmp_path / "notes.jpg").write_text("not a picture", encoding="utf-8")
    stream = _Stream(tty=True)
    photos = CollectPhotoFingerprints().call(
        folder=str(tmp_path),
        paths=("good.jpg", "notes.jpg"),
        stream=stream,
        clock=lambda: 0.0,
    )
    skip = "Skipping, not an image: notes.jpg\n"
    text = stream.getvalue()
    before, after = text.split(skip)
    assert [photo.path for photo in photos] == ["good.jpg"]
    assert before.endswith("\r\x1b[2K")
    assert after.startswith("\rFingerprinting 2 of 2")


def test_an_empty_list_prints_nothing(tmp_path: Path) -> None:
    stream = _Stream(tty=True)
    photos = CollectPhotoFingerprints().call(
        folder=str(tmp_path),
        paths=(),
        stream=stream,
        clock=lambda: 0.0,
    )
    assert photos == ()
    assert stream.getvalue() == ""


def test_redraws_wait_until_the_interval_except_the_last_item() -> None:
    stream = _Stream(tty=True)
    progress = FingerprintProgress(
        label="Fingerprinting",
        stream=stream,
        clock=lambda: 0.0,
    )
    progress.draw(done=1, total=3, cached=0)
    progress.draw(done=2, total=3, cached=0)
    progress.draw(done=3, total=3, cached=0)
    progress.finish(done=3, total=3, cached=0)
    text = stream.getvalue()
    assert "\rFingerprinting 1 of 3 (0 from cache)" in text
    assert "2 of 3" not in text
    assert text.endswith("\rFingerprinting 3 of 3 (0 from cache)\n")


def test_counts_use_thousands_separators() -> None:
    stream = _Stream(tty=True)
    progress = FingerprintProgress(
        label="Fingerprinting",
        stream=stream,
        clock=lambda: 0.0,
    )
    progress.draw(done=1234, total=50000, cached=980)
    progress.finish(done=1234, total=50000, cached=980)
    line = "\rFingerprinting 1,234 of 50,000 (980 from cache)\n"
    assert stream.getvalue().endswith(line)
