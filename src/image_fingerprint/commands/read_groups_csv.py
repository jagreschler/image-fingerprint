import csv
from pathlib import Path

from image_fingerprint.value_objects.grouped_file import GroupedFile


class ReadGroupsCsv:
    def call(self, *, path: str) -> tuple[GroupedFile, ...]:
        csv_path = Path(path)
        if not csv_path.is_file():
            raise FileNotFoundError(path)
        files = []
        with csv_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            for record in reader:
                grouped = GroupedFile(group=int(record["group"]), path=record["path"])
                files.append(grouped)
        return tuple(files)
