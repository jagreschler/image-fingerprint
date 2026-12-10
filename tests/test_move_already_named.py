import subprocess
from pathlib import Path

from image_fingerprint.commands.plan_renames import PlanRenames
from image_fingerprint.commands.read_modified_time import ReadModifiedTime
from image_fingerprint.value_objects.grouped_file import GroupedFile
from tests.image_builders import save_checkerboard
from tests.rename_plan_doubles import GuidList

GUID = "11111111-1111-4111-8111-111111111111"
EDITED = f"{GUID}-edited-2020-01-02-03-04-05.jpg"
ORIGINAL = f"{GUID}-original.jpg"


def test_a_correct_name_already_in_the_guid_folder_has_no_row(tmp_path: Path) -> None:
    folder = tmp_path / "library"
    root = folder / "sorted"
    original = root / "1" / ORIGINAL
    edited = root / "1" / EDITED
    original.parent.mkdir(parents=True)
    picture = save_checkerboard(original, size=64).read_bytes()
    edited.write_bytes(picture)
    files = (
        GroupedFile(group=1, path=original.relative_to(folder).as_posix()),
        GroupedFile(group=1, path=edited.relative_to(folder).as_posix()),
    )
    command = PlanRenames()
    rows = command.call(
        folder=str(folder),
        files=files,
        new_guid=GuidList(),
        modified_time=ReadModifiedTime(),
        move_to=str(root),
        depth=1,
    )
    assert rows == ()


def test_sort_moves_correct_names_into_the_guid_folder_and_undo_restores(
    tmp_path: Path,
) -> None:
    folder = tmp_path / "library"
    inbox = folder / "inbox"
    inbox.mkdir(parents=True)
    root = folder / "sorted"
    picture = save_checkerboard(inbox / ORIGINAL, size=64).read_bytes()
    (inbox / EDITED).write_bytes(picture)
    first = _sort(folder, root, tmp_path)
    assert first.returncode == 0, first.stderr
    assert "Renamed 2 files" in first.stdout
    placed = root / "1"
    assert (placed / ORIGINAL).read_bytes() == picture
    assert (placed / EDITED).read_bytes() == picture
    assert not (inbox / ORIGINAL).exists()
    again = _sort(folder, root, tmp_path)
    assert again.returncode == 0, again.stderr
    assert "0 files to rename" in again.stdout
    assert "Renamed" not in again.stdout
    undo = next(tmp_path.glob("undo-*.csv"))
    restored = subprocess.run(
        ["image-fingerprint", "undo-renames", str(undo)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert restored.returncode == 0, restored.stderr
    assert (inbox / ORIGINAL).read_bytes() == picture
    assert (inbox / EDITED).read_bytes() == picture


def _sort(folder: Path, root: Path, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["image-fingerprint", "sort", str(folder), "--move-to", str(root)],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
