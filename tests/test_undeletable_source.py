from datetime import datetime
from pathlib import Path

import pytest

from tests.image_builders import save_checkerboard
from tests.test_cross_device_move import (
    _jpeg_files,
    _raise_exdev_across_directories,
    _sort,
)


def test_an_undeletable_source_is_not_left_at_the_destination(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    _raise_exdev_across_directories(monkeypatch)
    inbox = tmp_path / "inbox"
    root = tmp_path / "sorted-by-guid"
    inbox.mkdir()
    shot = save_checkerboard(inbox / "older.jpg", size=64)
    copy = inbox / "newer.jpg"
    copy.write_bytes(shot.read_bytes())
    before = _jpeg_files(inbox)
    _block_unlink(monkeypatch, inbox)
    with pytest.raises(SystemExit) as caught:
        _sort((inbox,), root, datetime(2026, 12, 9, 19, 4, 0))
    assert caught.value.code == 1
    failed = capsys.readouterr()
    assert "Rename failed" in failed.err
    assert "Read-only file system" in failed.err
    assert "Traceback" not in failed.err
    assert _jpeg_files(inbox) == before
    assert _jpeg_files(root) == {}


def _block_unlink(monkeypatch: pytest.MonkeyPatch, folder: Path) -> None:
    original = Path.unlink

    def unlink(self: Path, *args: object, **kwargs: object) -> None:
        if self.parent == folder:
            raise PermissionError("Read-only file system")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "unlink", unlink)
