import subprocess
from pathlib import Path

from PIL import Image

EXAMPLE = "f1bd5a37-5273-4678-8829-1f6be7905a78"


def test_sort_puts_every_file_at_depth_two_and_undo_restores(tmp_path: Path) -> None:
    library = tmp_path / "library"
    inbox = library / "inbox"
    inbox.mkdir(parents=True)
    root = library / "by-guid"
    before: dict[str, bytes] = {}
    for index in range(8):
        guid = f"a{index:07x}-1111-4111-8111-111111111111"
        _pair(inbox, guid, index, before, library)
    deep = root / EXAMPLE[0]
    deep.mkdir(parents=True)
    _pair(deep, EXAMPLE, 40, before, library)
    completed = _sort(library, root, tmp_path)
    assert completed.returncode == 0, completed.stderr
    assert "Traceback" not in completed.stderr
    jpegs = sorted(root.rglob("*.jpg"))
    assert len(jpegs) == 18
    assert list(inbox.rglob("*.jpg")) == []
    for path in jpegs:
        relative = path.relative_to(root)
        guid = path.name[:36].lower()
        assert relative.parts == (guid[0], guid[:2], path.name)
    plan = next(tmp_path.glob("plan-*.csv"))
    assert "depth" in plan.read_text(encoding="utf-8").splitlines()[0]
    again = _sort(library, root, tmp_path)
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
        path.relative_to(library).as_posix(): path.read_bytes()
        for path in library.rglob("*.jpg")
    }
    assert after == before


def _pair(
    folder: Path,
    guid: str,
    index: int,
    recorded: dict[str, bytes],
    library: Path,
) -> None:
    original = folder / f"{guid}-original.jpg"
    edited = folder / f"{guid}-edited-2020-01-02-03-04-{index:02d}.jpg"
    _save_distinct(original, index)
    edited.write_bytes(original.read_bytes())
    recorded[original.relative_to(library).as_posix()] = original.read_bytes()
    recorded[edited.relative_to(library).as_posix()] = edited.read_bytes()


def _save_distinct(path: Path, index: int) -> None:
    image = Image.new("L", (64, 64), 0)
    pixels = image.load()
    for x_index in range(64):
        band = (x_index // 4) ^ index
        shade = 255 if band % 2 == 0 else 0
        for y_index in range(64):
            pixels[x_index, y_index] = shade
    image.save(path)


def _sort(library: Path, root: Path, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "image-fingerprint",
            "sort",
            str(library),
            "--move-to",
            str(root),
            "--per-folder",
            "1",
        ],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
