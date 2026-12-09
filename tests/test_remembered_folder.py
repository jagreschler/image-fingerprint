import csv
import subprocess
from pathlib import Path

from tests.image_builders import save_checkerboard, save_resized_copy
from tests.rename_apply_helpers import file_bytes, place


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["image-fingerprint", *args],
        capture_output=True,
        text=True,
        check=False,
    )


def write_groups(path: Path, folder: Path, photos: tuple[str, ...]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["group", "path", "fingerprint"])
        for photo in photos:
            writer.writerow([1, photo, "0" * 16])


def column(path: Path, name: str) -> list[str]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [row[name] for row in csv.DictReader(handle)]


def test_commands_reuse_the_folder_stored_in_the_csv(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    checker = save_checkerboard(folder / "checker.jpg", size=32)
    save_resized_copy(checker, folder / "copy.jpg", size=16)
    before = file_bytes(folder)
    groups = tmp_path / "groups.csv"
    plan = tmp_path / "plan.csv"
    undo = tmp_path / "undo.csv"
    grouped = run(["group", str(folder), "--output", str(groups)])
    assert grouped.returncode == 0
    assert column(groups, "folder") == [str(folder.resolve()), str(folder.resolve())]
    planned = run(["rename-plan", str(groups), "--output", str(plan)])
    assert planned.returncode == 0
    assert planned.stderr == ""
    assert column(plan, "folder") == [str(folder.resolve()), str(folder.resolve())]
    applied = run(["apply-renames", str(plan), "--undo", str(undo)])
    assert applied.returncode == 0
    assert file_bytes(folder) != before
    assert column(undo, "folder") == [str(folder.resolve()), str(folder.resolve())]
    restored = run(["undo-renames", str(undo)])
    assert restored.returncode == 0
    assert restored.stderr == ""
    assert file_bytes(folder) == before


def test_folder_flag_overrides_the_stored_folder(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "b.jpg", b"bbb")
    groups = tmp_path / "groups.csv"
    with groups.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["group", "path", "fingerprint", "folder"])
        writer.writerow([1, "a.jpg", "0" * 16, str(tmp_path / "elsewhere")])
        writer.writerow([1, "b.jpg", "0" * 16, str(tmp_path / "elsewhere")])
    plan = tmp_path / "plan.csv"
    completed = run(
        [
            "rename-plan",
            str(groups),
            "--folder",
            str(folder),
            "--output",
            str(plan),
        ]
    )
    assert completed.returncode == 0
    assert column(plan, "folder") == [str(folder.resolve()), str(folder.resolve())]


def test_old_groups_csv_still_accepts_a_folder_flag(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    place(folder, "b.jpg", b"bbb")
    groups = tmp_path / "groups.csv"
    write_groups(groups, folder, ("a.jpg", "b.jpg"))
    plan = tmp_path / "plan.csv"
    completed = run(
        [
            "rename-plan",
            str(groups),
            "--folder",
            str(folder),
            "--output",
            str(plan),
        ]
    )
    assert completed.returncode == 0
    assert completed.stderr == ""
    assert len(column(plan, "folder")) == 2


def test_a_csv_with_no_folder_asks_for_the_flag(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    place(folder, "a.jpg", b"aaa")
    before = file_bytes(folder)
    plan = tmp_path / "plan.csv"
    with plan.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["old_path", "new_path"])
        writer.writerow(["a.jpg", "b.jpg"])
    completed = run(["apply-renames", str(plan), "--undo", str(tmp_path / "undo.csv")])
    error_line = completed.stderr.strip()
    assert completed.returncode == 1
    assert completed.stdout == ""
    assert "\n" not in error_line
    assert "Traceback" not in completed.stderr
    assert error_line == f"No folder in {plan}. Pass --folder."
    assert file_bytes(folder) == before
    assert not (tmp_path / "undo.csv").exists()
