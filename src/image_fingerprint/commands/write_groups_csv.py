import csv
from pathlib import Path

from image_fingerprint.value_objects.grouped_photo import GroupedPhoto


class WriteGroupsCsv:
    def call(self, *, rows: tuple[GroupedPhoto, ...], output: str) -> None:
        output_path = Path(output)
        with output_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["group", "path", "fingerprint"])
            for row in rows:
                writer.writerow([row.group, row.path, row.fingerprint])
