import subprocess
from pathlib import Path

from PIL import Image

from tests.group_cli_helpers import file_bytes
from tests.image_builders import save_checkerboard, save_resized_copy

GUID = "ABCDEFAB-1234-4234-8234-1234567890ab"


def run_sort(folder: Path, root: Path, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["image-fingerprint", "sort", str(folder), "--move-to", str(root)],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


def test_sort_moves_a_pair_and_undo_puts_it_back(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    original = save_checkerboard(folder / f"{GUID}-orig.jpg", size=64)
    save_resized_copy(original, folder / f"{GUID}-edit-px.jpg", size=32)
    Image.new("L", (64, 64), 180).save(folder / "stray.jpg")
    before = file_bytes(folder)
    root = tmp_path / "by-guid"
    completed = run_sort(folder, root, tmp_path)
    assert completed.returncode == 0
    assert "Traceback" not in completed.stderr
    assert "photos in" in completed.stdout
    assert "files to rename" in completed.stdout
    assert "Renamed 2 files -> undo:" in completed.stdout
    moved = list((root / "a").glob("*.jpg"))
    assert len(moved) == 2
    assert (folder / "stray.jpg").read_bytes() == before["stray.jpg"]
    undo = next(tmp_path.glob("undo-*.csv"))
    restored = subprocess.run(
        ["image-fingerprint", "undo-renames", str(undo)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert restored.returncode == 0
    assert file_bytes(folder) == before


def test_an_empty_plan_renames_nothing(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    save_checkerboard(folder / "only.jpg", size=32)
    before = file_bytes(folder)
    root = tmp_path / "by-guid"
    completed = run_sort(folder, root, tmp_path)
    assert completed.returncode == 0
    assert "0 files to rename" in completed.stdout
    assert "Renamed" not in completed.stdout
    assert file_bytes(folder) == before
    assert list(tmp_path.glob("undo-*.csv")) == []
    assert not root.exists()


def test_an_existing_destination_renames_nothing(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    original = save_checkerboard(folder / f"{GUID}-orig.jpg", size=64)
    save_resized_copy(original, folder / f"{GUID}-edit-px.jpg", size=32)
    before = file_bytes(folder)
    root = tmp_path / "by-guid"
    taken = root / "a" / f"{GUID}-original.jpg"
    taken.parent.mkdir(parents=True)
    taken.write_bytes(b"taken")
    completed = run_sort(folder, root, tmp_path)
    assert completed.returncode == 1
    assert "Name already used" in completed.stderr
    assert "Traceback" not in completed.stderr
    assert file_bytes(folder) == before
    assert taken.read_bytes() == b"taken"
    assert list(tmp_path.glob("undo-*.csv")) == []
