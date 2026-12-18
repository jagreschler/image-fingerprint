import csv
import shlex
from datetime import datetime
from pathlib import Path

import pytest

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.entry_points.group_subcommand import group_subcommand
from image_fingerprint.entry_points.rename_plan_subcommand import (
    rename_plan_subcommand,
)
from image_fingerprint.entry_points.sort_subcommand import sort_subcommand
from tests.group_cli_helpers import read_groups
from tests.image_builders import save_checkerboard, save_truncated_jpeg

WHEN = datetime(2026, 12, 17, 12, 0, 0)


def test_empty_files_are_reported_apart_from_non_images(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "my photos"
    folder.mkdir()
    nested = folder / "nested"
    nested.mkdir()
    (nested / "empty.jpg").write_bytes(b"")
    (folder / "notes.jpg").write_text("not a picture", encoding="utf-8")
    save_checkerboard(folder / "whole.jpg", size=32)
    save_truncated_jpeg(folder / "short.jpg")
    group_subcommand(
        folders=(str(folder),),
        threshold=DEFAULT_THRESHOLD,
        now=WHEN,
    )
    captured = capsys.readouterr()
    command = f"find {shlex.quote(str(folder))} -size 0 -print -delete"
    assert f"Found 1 empty file in {folder}:\n{command}" in captured.out
    assert "Skipping, not an image: notes.jpg" in captured.err
    assert "empty.jpg" not in captured.err
    listed = [row["path"] for row in read_groups(tmp_path / "groups-2026-12-17-12-00-00.csv")]
    assert "nested/empty.jpg" not in listed
    assert "notes.jpg" not in listed
    repair = (tmp_path / "needs-repair-2026-12-17-12-00-00.csv").read_text(encoding="utf-8")
    assert "short.jpg" in repair
    assert "empty.jpg" not in repair
    assert (nested / "empty.jpg").is_file()
    assert (folder / "notes.jpg").stat().st_size > 0


def test_delete_empty_removes_only_empty_files_and_a_rerun_is_quiet(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    empty = folder / "empty.jpg"
    empty.write_bytes(b"")
    notes = folder / "notes.jpg"
    notes.write_text("not a picture", encoding="utf-8")
    whole = save_checkerboard(folder / "whole.jpg", size=32)
    group_subcommand(
        folders=(str(folder),),
        threshold=DEFAULT_THRESHOLD,
        now=WHEN,
        delete_empty=True,
    )
    first = capsys.readouterr()
    assert f"Deleted 1 empty file in {folder}" in first.out
    assert "find " not in first.out
    assert not empty.exists()
    assert notes.read_text(encoding="utf-8") == "not a picture"
    assert whole.stat().st_size > 0
    group_subcommand(
        folders=(str(folder),),
        threshold=DEFAULT_THRESHOLD,
        now=WHEN,
        delete_empty=True,
    )
    second = capsys.readouterr()
    assert "Deleted" not in second.out
    assert "find " not in second.out
    assert notes.is_file()
    assert whole.is_file()


def test_sort_delete_empty_reports_each_scanned_root_once(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "inbox"
    folder.mkdir()
    library = tmp_path / "library"
    library.mkdir()
    (folder / "empty.txt").write_bytes(b"")
    (library / "blank.jpg").write_bytes(b"")
    kept = library / "keep.txt"
    kept.write_text("keep", encoding="utf-8")
    whole = save_checkerboard(folder / "whole.jpg", size=32)
    sort_subcommand(
        folders=(str(folder),),
        threshold=DEFAULT_THRESHOLD,
        move_to=str(library),
        now=WHEN,
        delete_empty=True,
    )
    captured = capsys.readouterr()
    assert captured.out.count(f"Deleted 1 empty file in {folder}") == 1
    assert captured.out.count(f"Deleted 1 empty file in {library}") == 1
    assert "find " not in captured.out
    assert not (folder / "empty.txt").exists()
    assert not (library / "blank.jpg").exists()
    assert kept.read_text(encoding="utf-8") == "keep"
    assert whole.stat().st_size > 0


def test_rename_plan_prints_the_find_command_and_leaves_the_file(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    empty = folder / "empty.txt"
    empty.write_bytes(b"")
    save_checkerboard(folder / "whole.jpg", size=32)
    csv_path = tmp_path / "groups.csv"
    _write_groups(csv_path, folder, ("whole.jpg",))
    rename_plan_subcommand(groups_csv=str(csv_path), now=WHEN)
    captured = capsys.readouterr()
    command = f"find {shlex.quote(str(folder))} -size 0 -print -delete"
    assert f"Found 1 empty file in {folder}:\n{command}" in captured.out
    assert empty.is_file()
    assert empty.stat().st_size == 0


def _write_groups(path: Path, folder: Path, names: tuple[str, ...]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["group", "path", "fingerprint", "folder"])
        for index, name in enumerate(names):
            writer.writerow([index, name, "0" * 16, str(folder.resolve())])
