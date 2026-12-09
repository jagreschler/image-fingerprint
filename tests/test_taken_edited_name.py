import os
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

from tests.image_builders import save_checkerboard

GUID = "11111111-1111-4111-8111-111111111111"
WHEN = datetime(2026, 12, 2, 10, 55, 4)


def test_taken_edited_names_move_forward_one_second_and_undo_restores(
    tmp_path: Path,
) -> None:
    folder = tmp_path / "library"
    root = folder / "sorted-by-guid"
    placed = root / "1"
    (folder / "one").mkdir(parents=True)
    placed.mkdir(parents=True)
    original = save_checkerboard(folder / "one" / "copy.jpg", size=64)
    picture = original.read_bytes()
    (folder / "two").mkdir()
    (folder / "two" / "copy.jpg").write_bytes(picture)
    (placed / f"{GUID}-original.jpg").write_bytes(picture)
    stamp = WHEN.strftime("%Y-%m-%d-%H-%M-%S")
    kept = placed / f"{GUID}-edited-{stamp}.jpg"
    kept.write_bytes(picture)
    epoch = WHEN.timestamp()
    os.utime(folder / "one" / "copy.jpg", (epoch, epoch))
    os.utime(folder / "two" / "copy.jpg", (epoch, epoch))
    completed = subprocess.run(
        ["image-fingerprint", "sort", str(folder), "--move-to", str(root)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    plus_one = (WHEN + timedelta(seconds=1)).strftime("%Y-%m-%d-%H-%M-%S")
    plus_two = (WHEN + timedelta(seconds=2)).strftime("%Y-%m-%d-%H-%M-%S")
    names = sorted(path.name for path in placed.iterdir())
    assert names == sorted(
        [
            f"{GUID}-edited-{plus_one}.jpg",
            f"{GUID}-edited-{plus_two}.jpg",
            f"{GUID}-edited-{stamp}.jpg",
            f"{GUID}-original.jpg",
        ]
    )
    assert kept.read_bytes() == picture
    moved = placed / f"{GUID}-edited-{plus_one}.jpg"
    assert datetime.fromtimestamp(moved.stat().st_mtime) == WHEN
    undo = next(tmp_path.glob("undo-*.csv"))
    restored = subprocess.run(
        ["image-fingerprint", "undo-renames", str(undo)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert restored.returncode == 0, restored.stderr
    assert (folder / "one" / "copy.jpg").read_bytes() == picture
    assert (folder / "two" / "copy.jpg").read_bytes() == picture
    assert kept.read_bytes() == picture
