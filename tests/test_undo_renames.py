from pathlib import Path

from image_fingerprint.commands.apply_renames import ApplyRenames
from image_fingerprint.commands.read_file_renames import ReadFileRenames
from image_fingerprint.commands.undo_renames import UndoRenames
from image_fingerprint.value_objects.file_rename import FileRename

from tests.rename_apply_helpers import file_bytes, place


def test_apply_then_undo_restores_names_and_bytes(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "b.jpg", b"bbb")
    before = file_bytes(folder)
    undo = tmp_path / "undo.csv"
    renames = (
        FileRename(old_path="a.jpg", new_path="b.jpg"),
        FileRename(old_path="b.jpg", new_path="a.jpg"),
    )
    applier = ApplyRenames()
    applied = applier.call(folder=str(folder), renames=renames, undo_path=str(undo))
    assert applied.renamed == 2
    reader = ReadFileRenames()
    recorded = reader.call(path=str(undo))
    restorer = UndoRenames()
    restored = restorer.call(folder=str(folder), renames=recorded)
    assert restored.problems == ()
    assert restored.renamed == 2
    assert file_bytes(folder) == before


def test_undo_refuses_a_collision_and_restores_nothing(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "b.jpg", b"aaa")
    place(folder, "a.jpg", b"other")
    before = file_bytes(folder)
    renames = (FileRename(old_path="b.jpg", new_path="a.jpg"),)
    restorer = UndoRenames()
    restored = restorer.call(folder=str(folder), renames=renames)
    assert restored.renamed == 0
    assert restored.problems == ("Name already used: a.jpg",)
    assert file_bytes(folder) == before
