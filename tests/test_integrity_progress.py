from datetime import datetime
from io import StringIO
from pathlib import Path

import pytest

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.commands.verify_file_integrity import VerifyFileIntegrity
from image_fingerprint.entry_points.group_subcommand import group_subcommand
from image_fingerprint.presenters.fingerprint_progress import FingerprintProgress
from tests.image_builders import save_checkerboard, save_truncated_jpeg

WHEN = datetime(2026, 12, 10, 4, 30, 0)


class _Stream(StringIO):
    def __init__(self, *, tty: bool) -> None:
        super().__init__()
        self._tty = tty

    def isatty(self) -> bool:
        return self._tty


def test_a_tty_shows_the_final_integrity_count(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    save_checkerboard(folder / "whole.jpg", size=32)
    save_truncated_jpeg(folder / "short.jpg")
    stream = _Stream(tty=True)
    missing = VerifyFileIntegrity().call(
        folder=str(folder),
        paths=("whole.jpg", "short.jpg"),
        stream=stream,
        clock=lambda: 0.0,
    )
    assert missing == ("short.jpg",)
    assert stream.getvalue().endswith("\rVerifying file integrity 2 of 2\n")


def test_a_non_tty_stream_stays_empty(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    save_truncated_jpeg(folder / "short.jpg")
    stream = _Stream(tty=False)
    missing = VerifyFileIntegrity().call(
        folder=str(folder),
        paths=("short.jpg",),
        stream=stream,
        clock=lambda: 0.0,
    )
    assert missing == ("short.jpg",)
    assert stream.getvalue() == ""


def test_an_empty_list_prints_nothing(tmp_path: Path) -> None:
    stream = _Stream(tty=True)
    missing = VerifyFileIntegrity().call(
        folder=str(tmp_path),
        paths=(),
        stream=stream,
        clock=lambda: 0.0,
    )
    assert missing == ()
    assert stream.getvalue() == ""


def test_redraws_wait_until_the_interval_except_the_last_file() -> None:
    stream = _Stream(tty=True)
    progress = FingerprintProgress(
        label="Verifying file integrity",
        stream=stream,
        clock=lambda: 0.0,
    )
    progress.draw(done=1, total=3)
    progress.draw(done=2, total=3)
    progress.draw(done=3, total=3)
    progress.finish(done=3, total=3)
    text = stream.getvalue()
    assert "\rVerifying file integrity 1 of 3" in text
    assert "2 of 3" not in text
    assert text.endswith("\rVerifying file integrity 3 of 3\n")


def test_counts_use_thousands_separators() -> None:
    stream = _Stream(tty=True)
    progress = FingerprintProgress(
        label="Verifying file integrity",
        stream=stream,
        clock=lambda: 0.0,
    )
    progress.draw(done=1234, total=17906)
    progress.finish(done=1234, total=17906)
    line = "\rVerifying file integrity 1,234 of 17,906\n"
    assert stream.getvalue().endswith(line)


def test_group_shows_integrity_progress_and_still_lists_a_short_jpeg(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "photos"
    folder.mkdir()
    save_checkerboard(folder / "whole.jpg", size=32)
    save_truncated_jpeg(folder / "short.jpg")
    stream = _Stream(tty=True)
    group_subcommand(
        folders=(str(folder),),
        threshold=DEFAULT_THRESHOLD,
        now=WHEN,
        stream=stream,
        clock=lambda: 0.0,
    )
    captured = capsys.readouterr()
    assert stream.getvalue().endswith("\rVerifying file integrity 2 of 2\n")
    assert "1 file needs repair -> needs-repair-2026-12-10-04-30-00.csv" in captured.out
    assert "from cache" not in stream.getvalue()
