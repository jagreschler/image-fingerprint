import errno
import os
import shutil
from datetime import datetime
from pathlib import Path

import pytest

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.entry_points.sort_subcommand import sort_subcommand
from image_fingerprint.entry_points.undo_renames_subcommand import (
    undo_renames_subcommand,
)
from tests.image_builders import save_checkerboard


def test_a_cross_device_move_keeps_mtime_and_undo_restores(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    _raise_exdev_across_directories(monkeypatch)
    inbox = tmp_path / "inbox"
    root = tmp_path / "sorted-by-guid"
    inbox.mkdir()
    older = save_checkerboard(inbox / "older.jpg", size=64)
    newer = inbox / "newer.jpg"
    newer.write_bytes(older.read_bytes())
    os.utime(older, ns=(1_700_000_000_000_000_000, 1_700_000_000_000_000_000))
    os.utime(newer, ns=(1_700_000_100_000_000_000, 1_700_000_100_000_000_000))
    before = _jpeg_files(inbox)
    _sort((inbox,), root, datetime(2026, 12, 9, 19, 0, 0))
    captured = capsys.readouterr()
    assert "Renamed 2 files" in captured.out
    assert _jpeg_files(inbox) == {}
    moved = _jpeg_files(root)
    assert sorted(moved.values()) == sorted(before.values())
    undo = next(tmp_path.glob("undo-*.csv"))
    undo_renames_subcommand(undo_path=str(undo))
    assert _jpeg_files(inbox) == before
    assert _jpeg_files(root) == {}


def test_a_rerun_finishes_a_partial_cross_device_move(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    _raise_exdev_across_directories(monkeypatch)
    state = {"fail": True, "count": 0}
    _fail_second_copy(monkeypatch, state)
    inbox = tmp_path / "inbox"
    root = tmp_path / "sorted-by-guid"
    inbox.mkdir()
    root.mkdir()
    older = save_checkerboard(inbox / "older.jpg", size=64)
    newer = inbox / "newer.jpg"
    newer.write_bytes(older.read_bytes())
    os.utime(older, ns=(1_700_000_000_000_000_000, 1_700_000_000_000_000_000))
    os.utime(newer, ns=(1_700_000_100_000_000_000, 1_700_000_100_000_000_000))
    before = _jpeg_files(inbox)
    with pytest.raises(SystemExit) as caught:
        _sort((inbox, root), root, datetime(2026, 12, 9, 19, 1, 0))
    assert caught.value.code == 1
    failed = capsys.readouterr()
    assert "Rename failed" in failed.err
    assert "Traceback" not in failed.err
    assert _partials(tmp_path) == []
    left = _jpeg_files(inbox)
    placed = _jpeg_files(root)
    assert len(left) == 1
    assert len(placed) == 1
    assert sorted([*left.values(), *placed.values()]) == sorted(before.values())
    state["fail"] = False
    _sort((inbox, root), root, datetime(2026, 12, 9, 19, 2, 0))
    finished = capsys.readouterr()
    assert "Renamed 1 file" in finished.out
    assert _jpeg_files(inbox) == {}
    assert sorted(_jpeg_files(root).values()) == sorted(before.values())
    _sort((inbox, root), root, datetime(2026, 12, 9, 19, 3, 0))
    again = capsys.readouterr()
    assert "0 files to rename" in again.out
    assert "Renamed" not in again.out


def _sort(folders: tuple[Path, ...], root: Path, now: datetime) -> None:
    sort_subcommand(
        folders=tuple(str(folder) for folder in folders),
        threshold=DEFAULT_THRESHOLD,
        move_to=str(root),
        now=now,
    )


def _raise_exdev_across_directories(monkeypatch: pytest.MonkeyPatch) -> None:
    original = os.rename

    def rename(src: str | Path, dst: str | Path) -> None:
        if Path(src).parent != Path(dst).parent:
            raise OSError(errno.EXDEV, "Invalid cross-device link")
        original(src, dst)

    monkeypatch.setattr(os, "rename", rename)


def _fail_second_copy(
    monkeypatch: pytest.MonkeyPatch,
    state: dict[str, bool | int],
) -> None:
    original = shutil.copy2

    def copy2(src: str | Path, dst: str | Path, *args: object, **kwargs: object) -> str:
        state["count"] = int(state["count"]) + 1
        if state["fail"] and int(state["count"]) == 2:
            Path(dst).write_bytes(b"partial")
            raise OSError("No space left on device")
        return original(src, dst, *args, **kwargs)

    monkeypatch.setattr(shutil, "copy2", copy2)


def _jpeg_files(folder: Path) -> dict[str, tuple[bytes, int]]:
    found: dict[str, tuple[bytes, int]] = {}
    if not folder.exists():
        return found
    for path in folder.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg"}:
            found[path.relative_to(folder).as_posix()] = (
                path.read_bytes(),
                path.stat().st_mtime_ns,
            )
    return found


def _partials(folder: Path) -> list[Path]:
    stray = []
    for path in folder.rglob("*"):
        if not path.is_file():
            continue
        if path.name.startswith(".move-file-") or path.read_bytes() == b"partial":
            stray.append(path)
    return stray
