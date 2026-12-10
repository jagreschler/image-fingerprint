import csv
from pathlib import Path


class WriteNeedsRepair:
    def call(self, *, paths: tuple[str, ...], output: str, folder: str) -> None:
        stored = str(Path(folder).resolve())
        with Path(output).open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["path", "folder"])
            for relative in paths:
                writer.writerow([relative, stored])
