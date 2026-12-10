import subprocess
from pathlib import Path

from image_fingerprint.commands.build_guid_folder_path import BuildGuidFolderPath
from tests.rename_apply_helpers import file_bytes, place, run_undo, write_plan

GUID = "ABCDEFAB-1234-4234-8234-1234567890ab"
NEW_NAME = f"{GUID}-original.jpg"


def run_move(plan: Path, folder: Path, root: Path, undo: Path):
    return subprocess.run(
        [
            "image-fingerprint",
            "apply-renames",
            str(plan),
            "--folder",
            str(folder),
            "--undo",
            str(undo),
            "--move-to",
            str(root),
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def test_uppercase_guid_lands_in_the_lowercase_folder(tmp_path: Path) -> None:
    command = BuildGuidFolderPath()
    path = command.call(root=str(tmp_path / "by-guid"), filename=NEW_NAME, depth=1)
    assert Path(path) == (tmp_path / "by-guid" / "a" / NEW_NAME).resolve()


def test_planned_file_moves_and_the_other_stays(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "shot.jpg", b"aaa")
    place(folder, "stray.jpg", b"zzz")
    root = tmp_path / "by-guid"
    plan = tmp_path / "plan.csv"
    write_plan(plan, (("shot.jpg", NEW_NAME),))
    undo = tmp_path / "undo.csv"
    completed = run_move(plan, folder, root, undo)
    assert completed.returncode == 0
    assert (root / "a" / NEW_NAME).read_bytes() == b"aaa"
    assert not (folder / "shot.jpg").exists()
    assert (folder / "stray.jpg").read_bytes() == b"zzz"


def test_undo_restores_the_original_folder_and_name(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "shot.jpg", b"aaa")
    before = file_bytes(folder)
    root = tmp_path / "by-guid"
    plan = tmp_path / "plan.csv"
    write_plan(plan, (("shot.jpg", NEW_NAME),))
    undo = tmp_path / "undo.csv"
    applied = run_move(plan, folder, root, undo)
    assert applied.returncode == 0
    restored = run_undo(undo, folder)
    assert restored.returncode == 0
    assert file_bytes(folder) == before
    assert not (root / "a" / NEW_NAME).exists()


def test_an_existing_destination_changes_nothing(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "shot.jpg", b"aaa")
    root = tmp_path / "by-guid"
    place(root, f"a/{NEW_NAME}", b"taken")
    before_photos = file_bytes(folder)
    before_root = file_bytes(root)
    plan = tmp_path / "plan.csv"
    write_plan(plan, (("shot.jpg", NEW_NAME),))
    undo = tmp_path / "undo.csv"
    completed = run_move(plan, folder, root, undo)
    assert completed.returncode == 1
    assert completed.stdout == ""
    assert "Traceback" not in completed.stderr
    assert "Name already used" in completed.stderr
    assert file_bytes(folder) == before_photos
    assert file_bytes(root) == before_root
    assert not undo.exists()


def test_a_file_already_in_its_guid_folder_is_renamed_there(tmp_path: Path) -> None:
    root = tmp_path / "by-guid"
    folder = root / "a"
    folder.mkdir(parents=True)
    current = f"{GUID}-orig.jpg"
    place(folder, current, b"aaa")
    plan = tmp_path / "plan.csv"
    write_plan(plan, ((current, NEW_NAME),))
    undo = tmp_path / "undo.csv"
    completed = run_move(plan, folder, root, undo)
    assert completed.returncode == 0
    assert (folder / NEW_NAME).read_bytes() == b"aaa"
    assert not (folder / current).exists()
