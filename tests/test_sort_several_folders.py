import os
import subprocess
from datetime import datetime
from pathlib import Path

from tests.group_cli_helpers import read_groups
from tests.image_builders import save_checkerboard, save_flat_with_stripe

GUID = "11111111-1111-4111-8111-111111111111"
ORIGINAL = f"{GUID}-original.jpg"
STAMP = "2020-01-02-03-04-05"


def test_photos_in_two_folders_sort_as_one_group(tmp_path: Path) -> None:
    library = tmp_path / "library"
    album_a = library / "album-a"
    album_b = library / "album-b"
    album_a.mkdir(parents=True)
    album_b.mkdir()
    picture = save_checkerboard(album_a / "keeper.jpg", size=64).read_bytes()
    (album_b / "copy.jpg").write_bytes(picture)
    root = tmp_path / "by-guid"
    first = _sort((album_a, album_b), root, tmp_path)
    assert first.returncode == 0, first.stderr
    assert "2 photos in 1 group" in first.stdout
    assert "Renamed 2 files" in first.stdout
    groups = read_groups(next(tmp_path.glob("groups-*.csv")))
    assert {row["group"] for row in groups} == {"1"}
    assert {row["folder"] for row in groups} == {str(library.resolve())}
    moved = list(root.rglob("*.jpg"))
    assert len(moved) == 2
    assert moved[0].parent == moved[1].parent
    names = sorted(path.name for path in moved)
    guid = names[0].split("-edited-")[0].split("-original")[0]
    assert f"{guid}-original.jpg" in names
    assert any(name.startswith(f"{guid}-edited-") for name in names)
    assert not (album_a / "keeper.jpg").exists()
    assert not (album_b / "copy.jpg").exists()
    again = _sort((album_a, album_b), root, tmp_path)
    assert again.returncode == 0, again.stderr
    assert "0 files to rename" in again.stdout
    assert "Renamed" not in again.stdout
    undo = next(tmp_path.glob("undo-*.csv"))
    restored = _undo(undo, tmp_path)
    assert restored.returncode == 0, restored.stderr
    assert (album_a / "keeper.jpg").read_bytes() == picture
    assert (album_b / "copy.jpg").read_bytes() == picture


def test_a_lookalike_adopts_the_guid_already_in_the_library(tmp_path: Path) -> None:
    inbox = tmp_path / "inbox"
    root = tmp_path / "library"
    placed = root / "1" / ORIGINAL
    placed.parent.mkdir(parents=True)
    inbox.mkdir()
    picture = save_checkerboard(placed, size=64).read_bytes()
    shot = inbox / "shot.jpg"
    shot.write_bytes(picture)
    when = datetime(2020, 1, 2, 3, 4, 5)
    os.utime(shot, (when.timestamp(), when.timestamp()))
    first = _sort((inbox, root), root, tmp_path)
    assert first.returncode == 0, first.stderr
    edited = root / "1" / f"{GUID}-edited-{STAMP}.jpg"
    assert edited.read_bytes() == picture
    assert placed.read_bytes() == picture
    assert not shot.exists()
    again = _sort((inbox, root), root, tmp_path)
    assert again.returncode == 0, again.stderr
    assert "0 files to rename" in again.stdout
    assert "Renamed" not in again.stdout
    assert placed.read_bytes() == picture
    undo = next(tmp_path.glob("undo-*.csv"))
    restored = _undo(undo, tmp_path)
    assert restored.returncode == 0, restored.stderr
    assert shot.read_bytes() == picture
    assert placed.read_bytes() == picture
    assert not edited.exists()


def test_an_overlapping_folder_counts_each_photo_once(tmp_path: Path) -> None:
    library = tmp_path / "library"
    nested = library / "nested"
    nested.mkdir(parents=True)
    save_checkerboard(library / "top.jpg", size=64)
    save_flat_with_stripe(nested / "inner.jpg")
    output = tmp_path / "groups.csv"
    completed = subprocess.run(
        ["image-fingerprint", "group", str(library), str(nested), "--output", str(output)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert "2 photos in 2 groups" in completed.stdout
    rows = read_groups(output)
    assert sorted(row["path"] for row in rows) == ["nested/inner.jpg", "top.jpg"]
    assert {row["folder"] for row in rows} == {str(library.resolve())}


def _sort(
    folders: tuple[Path, ...],
    root: Path,
    cwd: Path,
) -> subprocess.CompletedProcess[str]:
    command = ["image-fingerprint", "sort", *(str(folder) for folder in folders)]
    command.extend(["--move-to", str(root)])
    return subprocess.run(
        command,
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


def _undo(undo: Path, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["image-fingerprint", "undo-renames", str(undo)],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
