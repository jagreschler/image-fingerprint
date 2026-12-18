import csv
from pathlib import Path

import pytest

from image_fingerprint.entry_points.repair_subcommand import repair_subcommand
from tests.image_builders import save_checkerboard, save_truncated_jpeg

MARKER = b"\xff\xd9"


def test_an_unreadable_file_is_reported_and_the_rest_are_repaired(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    short = save_truncated_jpeg(folder / "short.jpg")
    whole = save_checkerboard(folder / "whole.jpg", size=32)
    blocked = folder / "blocked.jpg"
    blocked.write_bytes(b"present")
    whole_before = whole.read_bytes()
    blocked_before = blocked.read_bytes()
    csv_path = _write_repair_csv(
        tmp_path / "needs-repair.csv",
        folder,
        ("blocked.jpg", "short.jpg", "whole.jpg"),
    )
    _raise_on_open(monkeypatch, name="blocked.jpg")
    repair_subcommand(repair_csv=str(csv_path))
    monkeypatch.undo()
    captured = capsys.readouterr()
    assert captured.err.strip() == "Can't read: blocked.jpg"
    assert captured.out.strip() == "Repaired 1 file, 1 already fine, 1 unreadable"
    assert short.read_bytes()[-2:] == MARKER
    assert whole.read_bytes() == whole_before
    assert blocked.read_bytes() == blocked_before


def _raise_on_open(monkeypatch: pytest.MonkeyPatch, *, name: str) -> None:
    real_open = Path.open

    def opening(self: Path, *args: object, **kwargs: object) -> object:
        if self.name == name:
            raise OSError(13, "Permission denied")
        return real_open(self, *args, **kwargs)

    monkeypatch.setattr(Path, "open", opening)


def _write_repair_csv(path: Path, folder: Path, names: tuple[str, ...]) -> Path:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["path", "folder"])
        for listed in names:
            writer.writerow([listed, str(folder.resolve())])
    return path
