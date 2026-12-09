import csv
import subprocess
from pathlib import Path


def place(folder: Path, relative: str, content: bytes) -> None:
    path = folder / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def file_bytes(folder: Path) -> dict[str, bytes]:
    recorded = {}
    for path in folder.rglob("*"):
        if path.is_file():
            recorded[path.relative_to(folder).as_posix()] = path.read_bytes()
    return recorded


def write_plan(path: Path, rows: tuple[tuple[str, str], ...]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["old_path", "new_path"])
        for old_path, new_path in rows:
            writer.writerow([old_path, new_path])


def run_apply(
    plan: Path,
    folder: Path,
    undo: Path,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "image-fingerprint",
            "apply-renames",
            str(plan),
            "--folder",
            str(folder),
            "--undo",
            str(undo),
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def run_undo(undo: Path, folder: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "image-fingerprint",
            "undo-renames",
            str(undo),
            "--folder",
            str(folder),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
