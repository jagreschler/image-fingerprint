import csv
from pathlib import Path

from image_fingerprint.commands.apply_renames import ApplyRenames
from image_fingerprint.value_objects.file_rename import FileRename

from tests.rename_apply_helpers import file_bytes, place


def apply_to(folder: Path, rows: tuple[tuple[str, str], ...], undo: Path):
    renames = tuple(
        FileRename(old_path=old_path, new_path=new_path) for old_path, new_path in rows
    )
    command = ApplyRenames()
    return command.call(folder=str(folder), renames=renames, undo_path=str(undo))


def test_missing_file_renames_nothing(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    before = file_bytes(folder)
    undo = tmp_path / "undo.csv"
    result = apply_to(folder, (("gone.jpg", "b.jpg"),), undo)
    assert result.renamed == 0
    assert result.problems == ("Missing file: gone.jpg",)
    assert file_bytes(folder) == before
    assert not undo.exists()


def test_existing_destination_renames_nothing(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "taken.jpg", b"zzz")
    before = file_bytes(folder)
    undo = tmp_path / "undo.csv"
    result = apply_to(folder, (("a.jpg", "taken.jpg"),), undo)
    assert result.renamed == 0
    assert result.problems == ("Name already used: taken.jpg",)
    assert file_bytes(folder) == before
    assert not undo.exists()


def test_every_problem_is_reported_before_any_rename(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "taken.jpg", b"zzz")
    before = file_bytes(folder)
    undo = tmp_path / "undo.csv"
    result = apply_to(
        folder,
        (("gone.jpg", "b.jpg"), ("a.jpg", "taken.jpg")),
        undo,
    )
    assert result.renamed == 0
    assert result.problems == (
        "Missing file: gone.jpg",
        "Name already used: taken.jpg",
    )
    assert file_bytes(folder) == before
    assert not undo.exists()


def test_chain_moves_each_file_once_without_changing_bytes(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "b.jpg", b"bbb")
    undo = tmp_path / "undo.csv"
    result = apply_to(
        folder,
        (("a.jpg", "b.jpg"), ("b.jpg", "c.jpg")),
        undo,
    )
    assert result.problems == ()
    assert result.renamed == 2
    assert file_bytes(folder) == {"b.jpg": b"aaa", "c.jpg": b"bbb"}


def test_swap_keeps_both_files(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "b.jpg", b"bbb")
    undo = tmp_path / "undo.csv"
    result = apply_to(
        folder,
        (("a.jpg", "b.jpg"), ("b.jpg", "a.jpg")),
        undo,
    )
    assert result.problems == ()
    assert result.renamed == 2
    assert file_bytes(folder) == {"a.jpg": b"bbb", "b.jpg": b"aaa"}


def test_equal_paths_are_skipped(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "b.jpg", b"bbb")
    undo = tmp_path / "undo.csv"
    result = apply_to(
        folder,
        (("a.jpg", "a.jpg"), ("b.jpg", "c.jpg")),
        undo,
    )
    assert result.problems == ()
    assert result.renamed == 1
    assert file_bytes(folder) == {"a.jpg": b"aaa", "c.jpg": b"bbb"}


def test_undo_file_records_finished_renames_in_reverse(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "b.jpg", b"bbb")
    undo = tmp_path / "undo.csv"
    apply_to(folder, (("a.jpg", "b.jpg"), ("b.jpg", "c.jpg")), undo)
    with undo.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    assert rows[0] == ["old_path", "new_path", "folder"]
    recorded = {(row[0], row[1]) for row in rows[1:]}
    assert recorded == {("b.jpg", "a.jpg"), ("c.jpg", "b.jpg")}


def test_existing_undo_file_is_left_untouched(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    before = file_bytes(folder)
    undo = tmp_path / "undo.csv"
    undo.write_text("keep\n", encoding="utf-8")
    result = apply_to(folder, (("a.jpg", "b.jpg"),), undo)
    assert result.renamed == 0
    assert result.problems == (f"Undo file already exists: {undo}",)
    assert file_bytes(folder) == before
    assert undo.read_text(encoding="utf-8") == "keep\n"
