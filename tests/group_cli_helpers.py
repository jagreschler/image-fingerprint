import csv
from pathlib import Path


def file_bytes(folder: Path) -> dict[str, bytes]:
    recorded = {}
    for path in folder.rglob("*"):
        if path.is_file():
            recorded[path.relative_to(folder).as_posix()] = path.read_bytes()
    return recorded


def read_groups(output: Path) -> list[dict[str, str]]:
    with output.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))
