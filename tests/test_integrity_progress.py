from datetime import datetime
from pathlib import Path

import pytest

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.entry_points.group_subcommand import group_subcommand
from image_fingerprint.queries.needs_end_marker_repair import NeedsEndMarkerRepair
from image_fingerprint.queries.verify_file_integrity import VerifyFileIntegrity
from tests.image_builders import save_checkerboard, save_truncated_jpeg
from tests.tty_stream import TtyStream

WHEN = datetime(2026, 12, 10, 4, 30, 0)


def test_a_short_jpeg_needs_repair_and_a_missing_file_raises(tmp_path: Path) -> None:
    whole = save_checkerboard(tmp_path / "whole.jpg", size=32)
    short = save_truncated_jpeg(tmp_path / "short.jpg")
    checker = NeedsEndMarkerRepair()
    assert checker.call(path=short) is True
    assert checker.call(path=whole) is False
    with pytest.raises(OSError):
        checker.call(path=tmp_path / "gone.jpg")


def test_an_unreadable_file_stays_off_the_integrity_list(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    save_truncated_jpeg(folder / "short.jpg")
    stream = TtyStream(tty=False)
    missing = VerifyFileIntegrity().call(
        folder=str(folder),
        paths=("short.jpg", "gone.jpg"),
        stream=stream,
    )
    assert missing == ("short.jpg",)
    assert stream.getvalue() == ""


def test_a_tty_shows_the_final_integrity_count(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    save_checkerboard(folder / "whole.jpg", size=32)
    save_truncated_jpeg(folder / "short.jpg")
    stream = TtyStream(tty=True)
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
    stream = TtyStream(tty=False)
    missing = VerifyFileIntegrity().call(
        folder=str(folder),
        paths=("short.jpg",),
        stream=stream,
        clock=lambda: 0.0,
    )
    assert missing == ("short.jpg",)
    assert stream.getvalue() == ""


def test_an_empty_list_prints_nothing(tmp_path: Path) -> None:
    stream = TtyStream(tty=True)
    missing = VerifyFileIntegrity().call(
        folder=str(tmp_path),
        paths=(),
        stream=stream,
        clock=lambda: 0.0,
    )
    assert missing == ()
    assert stream.getvalue() == ""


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
    stream = TtyStream(tty=True)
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
