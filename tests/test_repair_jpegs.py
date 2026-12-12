import csv
import os
import subprocess
from datetime import datetime
from pathlib import Path

import pytest
from PIL import Image, ImageFile

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.entry_points.sort_subcommand import sort_subcommand
from tests.image_builders import save_checkerboard, save_truncated_jpeg

WHEN = datetime(2026, 12, 9, 17, 19, 0)
MARKER = b"\xff\xd9"


def test_sort_lists_a_jpeg_missing_its_end_marker(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "photos"
    folder.mkdir()
    save_checkerboard(folder / "whole.jpg", size=32)
    save_truncated_jpeg(folder / "short.jpg")
    sort_subcommand(
        folders=(str(folder),),
        threshold=DEFAULT_THRESHOLD,
        now=WHEN,
    )
    captured = capsys.readouterr()
    assert "1 file needs repair -> needs-repair-2026-12-09-17-19-00.csv" in captured.out
    assert "image-fingerprint repair needs-repair-2026-12-09-17-19-00.csv" in captured.out
    listed = _rows(tmp_path / "needs-repair-2026-12-09-17-19-00.csv")
    assert [row["path"] for row in listed] == ["short.jpg"]
    assert listed[0]["folder"] == str(folder.resolve())


def test_repair_appends_the_end_marker_and_a_rerun_changes_nothing(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    short = save_truncated_jpeg(folder / "short.jpg")
    whole = save_checkerboard(folder / "whole.jpg", size=32)
    whole_before = whole.read_bytes()
    csv_path = _write_repair_csv(tmp_path / "needs-repair.csv", folder, ("short.jpg", "whole.jpg"))
    first = _repair(csv_path)
    assert first.returncode == 0, first.stderr
    assert "Repaired 1 file, 1 already fine" in first.stdout
    assert short.read_bytes()[-2:] == MARKER
    _opens_without_truncated_loading(short)
    repaired = short.read_bytes()
    again = _repair(csv_path)
    assert again.returncode == 0, again.stderr
    assert "Repaired 0 files, 2 already fine" in again.stdout
    assert short.read_bytes() == repaired
    assert whole.read_bytes() == whole_before


def test_a_repaired_file_keeps_its_modified_time(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    short = save_truncated_jpeg(folder / "short.jpg")
    stamp = 1_700_000_000_000_000_000
    os.utime(short, ns=(stamp, stamp))
    csv_path = _write_repair_csv(tmp_path / "needs-repair.csv", folder, ("short.jpg",))
    completed = _repair(csv_path)
    assert completed.returncode == 0, completed.stderr
    assert short.stat().st_mtime_ns == stamp


def test_a_missing_file_is_skipped(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    csv_path = _write_repair_csv(tmp_path / "needs-repair.csv", folder, ("gone.jpg",))
    completed = _repair(csv_path)
    assert completed.returncode == 0, completed.stderr
    assert completed.stderr.strip() == "Missing file: gone.jpg"
    assert "Traceback" not in completed.stderr
    assert "Repaired 0 files, 0 already fine" in completed.stdout


def _repair(csv_path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["image-fingerprint", "repair", str(csv_path)],
        capture_output=True,
        text=True,
        check=False,
    )


def _write_repair_csv(path: Path, folder: Path, names: tuple[str, ...]) -> Path:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["path", "folder"])
        for name in names:
            writer.writerow([name, str(folder.resolve())])
    return path


def _rows(csv_path: Path) -> list[dict[str, str]]:
    with csv_path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _opens_without_truncated_loading(path: Path) -> None:
    saved = ImageFile.LOAD_TRUNCATED_IMAGES
    ImageFile.LOAD_TRUNCATED_IMAGES = False
    try:
        with Image.open(path) as image:
            image.load()
    finally:
        ImageFile.LOAD_TRUNCATED_IMAGES = saved
