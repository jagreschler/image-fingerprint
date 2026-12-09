import csv
from pathlib import Path

import pytest

from image_fingerprint.commands.apply_renames import ApplyRenames
from image_fingerprint.entry_points.apply_renames_subcommand import (
    apply_renames_subcommand,
)
from image_fingerprint.entry_points.undo_renames_subcommand import (
    undo_renames_subcommand,
)
from image_fingerprint.value_objects.file_rename import FileRename

from tests.rename_apply_helpers import file_bytes, place, write_plan


def fail_on_second_rename(monkeypatch: pytest.MonkeyPatch) -> None:
    original = Path.rename
    calls = {"count": 0}

    def rename(self: Path, target: Path) -> Path:
        calls["count"] += 1
        if calls["count"] == 2:
            raise PermissionError("Permission denied")
        return original(self, target)

    monkeypatch.setattr(Path, "rename", rename)


def test_second_rename_keeps_the_first_undo_row(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "b.jpg", b"bbb")
    plan = tmp_path / "plan.csv"
    write_plan(plan, (("a.jpg", "one.jpg"), ("b.jpg", "two.jpg")))
    undo = tmp_path / "undo.csv"
    fail_on_second_rename(monkeypatch)
    with pytest.raises(SystemExit) as caught:
        apply_renames_subcommand(
            plan_path=str(plan),
            folder=str(folder),
            undo_path=str(undo),
        )
    assert caught.value.code == 1
    captured = capsys.readouterr()
    message = (
        "Rename failed: b.jpg -> two.jpg (Permission denied). "
        f"Undo file lists what was done: {undo}"
    )
    assert captured.out == ""
    assert captured.err == f"{message}\n"
    assert "Traceback" not in captured.err
    with undo.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    assert [row[:2] for row in rows] == [["old_path", "new_path"], ["one.jpg", "a.jpg"]]
    assert rows[1][2] == str(folder.resolve())
    assert (folder / "one.jpg").read_bytes() == b"aaa"
    assert (folder / "b.jpg").read_bytes() == b"bbb"


def test_undo_reports_a_restore_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "one.jpg", b"aaa")
    place(folder, "two.jpg", b"bbb")
    undo = tmp_path / "undo.csv"
    write_plan(undo, (("one.jpg", "a.jpg"), ("two.jpg", "b.jpg")))
    before_undo = undo.read_bytes()
    fail_on_second_rename(monkeypatch)
    with pytest.raises(SystemExit) as caught:
        undo_renames_subcommand(undo_path=str(undo), folder=str(folder))
    assert caught.value.code == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "Restore failed: two.jpg -> b.jpg (Permission denied)\n"
    assert undo.read_bytes() == before_undo
    assert (folder / "a.jpg").read_bytes() == b"aaa"
    assert (folder / "two.jpg").read_bytes() == b"bbb"


def test_missing_destination_folder_renames_nothing(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    before = file_bytes(folder)
    undo = tmp_path / "undo.csv"
    renames = (FileRename(old_path="a.jpg", new_path="gone/b.jpg"),)
    command = ApplyRenames()
    result = command.call(folder=str(folder), renames=renames, undo_path=str(undo))
    assert result.renamed == 0
    assert result.problems == ("Missing folder: gone",)
    assert file_bytes(folder) == before
    assert not undo.exists()
