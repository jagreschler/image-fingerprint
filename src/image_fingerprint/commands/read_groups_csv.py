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
            fieldnames = reader.fieldnames or []
            if "group" not in fieldnames or "path" not in fieldnames:
                raise ValueError(path)
            for record in reader:
                try:
                    group = int(record["group"])
                    relative = record["path"]
                except (KeyError, TypeError, ValueError) as error:
                    raise ValueError(path) from error
                if relative is None or relative == "":
                    raise ValueError(path)
                grouped = GroupedFile(group=group, path=relative)
                files.append(grouped)
        return tuple(files)
