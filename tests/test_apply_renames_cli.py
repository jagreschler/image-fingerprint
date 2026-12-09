from pathlib import Path

from tests.cli_assertions import assert_one_line_cli_error
from tests.rename_apply_helpers import file_bytes, place, run_apply, run_undo, write_plan


def test_collision_prints_one_line_and_renames_nothing(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "taken.jpg", b"zzz")
    before = file_bytes(folder)
    plan = tmp_path / "plan.csv"
    write_plan(plan, (("a.jpg", "taken.jpg"),))
    undo = tmp_path / "undo.csv"
    completed = run_apply(plan, folder, undo)
    error_line = completed.stderr.strip()
    assert completed.returncode == 1
    assert completed.stdout == ""
    assert "\n" not in error_line
    assert "Traceback" not in completed.stderr
    assert error_line == "Name already used: taken.jpg"
    assert file_bytes(folder) == before
    assert not undo.exists()


def test_apply_summary_pluralizes_and_undo_restores(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "b.jpg", b"bbb")
    before = file_bytes(folder)
    plan = tmp_path / "plan.csv"
    write_plan(plan, (("a.jpg", "one.jpg"), ("b.jpg", "two.jpg")))
    undo = tmp_path / "undo.csv"
    applied = run_apply(plan, folder, undo)
    assert applied.returncode == 0
    assert applied.stderr == ""
    assert applied.stdout == f"Renamed 2 files -> undo: {undo}\n"
    assert file_bytes(folder) == {"one.jpg": b"aaa", "two.jpg": b"bbb"}
    restored = run_undo(undo, folder)
    assert restored.returncode == 0
    assert restored.stderr == ""
    assert restored.stdout == "Restored 2 files\n"
    assert file_bytes(folder) == before


def test_one_rename_uses_the_singular(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    plan = tmp_path / "plan.csv"
    write_plan(plan, (("a.jpg", "b.jpg"),))
    undo = tmp_path / "undo.csv"
    applied = run_apply(plan, folder, undo)
    assert applied.stdout == f"Renamed 1 file -> undo: {undo}\n"
    restored = run_undo(undo, folder)
    assert restored.stdout == "Restored 1 file\n"
    assert file_bytes(folder) == {"a.jpg": b"aaa"}


def test_missing_plan_is_one_line(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    missing = tmp_path / "missing.csv"
    undo = tmp_path / "undo.csv"
    completed = run_apply(missing, folder, undo)
    assert_one_line_cli_error(completed, missing, "file")
    assert not undo.exists()


def test_bad_plan_is_one_line(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    plan = tmp_path / "plan.csv"
    plan.write_text("name,size\n", encoding="utf-8")
    undo = tmp_path / "undo.csv"
    completed = run_apply(plan, folder, undo)
    assert_one_line_cli_error(completed, plan, "csv")
    assert not undo.exists()


def test_missing_undo_csv_is_one_line(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    missing = tmp_path / "missing.csv"
    completed = run_undo(missing, folder)
    assert_one_line_cli_error(completed, missing, "file")


def test_missing_undo_directory_blames_the_undo_file(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    before = file_bytes(folder)
    plan = tmp_path / "plan.csv"
    write_plan(plan, (("a.jpg", "b.jpg"),))
    undo = tmp_path / "missing" / "undo.csv"
    completed = run_apply(plan, folder, undo)
    assert_one_line_cli_error(completed, undo, "write")
    assert file_bytes(folder) == before


def test_bad_undo_csv_is_one_line(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    undo = tmp_path / "undo.csv"
    undo.write_text("name\n", encoding="utf-8")
    before = file_bytes(folder)
    completed = run_undo(undo, folder)
    assert_one_line_cli_error(completed, undo, "csv")
    assert file_bytes(folder) == before
