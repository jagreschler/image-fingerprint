import subprocess
from pathlib import Path

from PIL import Image


def test_sort_moves_a_depth_one_library_to_depth_two_and_undo_restores(
    tmp_path: Path,
) -> None:
    root = tmp_path / "library"
    before: dict[str, bytes] = {}
    for index in range(17):
        guid = f"{index:02x}000000-1111-4111-8111-111111111111"
        path = root / guid[0] / f"{guid}-original.jpg"
        path.parent.mkdir(parents=True, exist_ok=True)
        _save(path, index)
        before[path.relative_to(root).as_posix()] = path.read_bytes()
    completed = _sort(root, tmp_path)
    assert completed.returncode == 0, completed.stderr
    assert "Traceback" not in completed.stderr
    assert "17 files to rename" in completed.stdout
    jpegs = sorted(root.rglob("*.jpg"))
    assert len(jpegs) == 17
    assert {path.name for path in jpegs} == {Path(relative).name for relative in before}
    for path in jpegs:
        relative = path.relative_to(root)
        guid = path.name[:36].lower()
        assert relative.parts == (guid[0], guid[:2], path.name)
    again = _sort(root, tmp_path)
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
    after = {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*.jpg")
    }
    assert after == before


def _save(path: Path, index: int) -> None:
    image = Image.new("L", (32, 32), 0)
    pixels = image.load()
    for x_index in range(32):
        shade = 255 if ((x_index // 2) ^ index) % 2 == 0 else 0
        for y_index in range(32):
            pixels[x_index, y_index] = shade
    image.save(path)


def _sort(root: Path, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "image-fingerprint",
            "sort",
            str(root),
            "--move-to",
            str(root),
            "--per-folder",
            "1",
            "--threshold",
            "0",
        ],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
